from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .audit import get_current_user
from .forms import CaseForm, HearingForm, SanctionForm
from .models import AuditLog, Case, Hearing, Offence, Sanction


def _can_view_case(user, case):
    if user.is_superuser or user.role in {user.Roles.ADMIN, user.Roles.OFFICER}:
        return True
    return case.hearings.filter(panel_members=user).exists()


def _audit(case, action, changes):
    user = get_current_user()
    if user and user.is_authenticated:
        AuditLog.objects.create(case=case, user=user, action=action, changes=changes)


@login_required
@permission_required('cases.view_case', raise_exception=True)
def case_list(request):
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    cases = Case.objects.select_related('student', 'offence', 'reported_by')
    if request.user.role == request.user.Roles.COMMITTEE and not request.user.is_superuser:
        cases = cases.filter(hearings__panel_members=request.user).distinct()
    if query:
        cases = cases.filter(Q(case_id__icontains=query) | Q(student__matric_no__icontains=query) | Q(student__full_name__icontains=query) | Q(offence__title__icontains=query))
    if status in Case.Status.values:
        cases = cases.filter(status=status)
    return render(request, 'cases/list.html', {'cases': cases, 'query': query, 'status': status, 'statuses': Case.Status.choices})


@login_required
@permission_required('cases.add_case', raise_exception=True)
def case_create(request):
    form = CaseForm(request.POST or None)
    if form.is_valid():
        case = form.save(commit=False)
        case.reported_by = request.user
        case.status = Case.Status.REPORTED
        case.save()
        _audit(case, AuditLog.Action.CREATE, {'status': case.status, 'student': case.student.matric_no, 'offence': case.offence.title})
        messages.success(request, f'{case.case_id} registered successfully.')
        return redirect('case_detail', case.pk)
    return render(request, 'cases/form.html', {'form': form, 'title': 'Register Disciplinary Case'})


@login_required
@permission_required('cases.view_case', raise_exception=True)
def case_detail(request, pk):
    case = get_object_or_404(Case.objects.select_related('student', 'offence', 'reported_by'), pk=pk)
    if not _can_view_case(request.user, case):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    can_schedule = request.user.has_perm('cases.add_hearing') and case.status in {Case.Status.REPORTED, Case.Status.INVESTIGATION, Case.Status.HEARING}
    can_verdict = request.user.has_perm('cases.change_case') and request.user.role == request.user.Roles.COMMITTEE and case.hearings.filter(panel_members=request.user).exists() and case.status == Case.Status.HEARING
    return render(request, 'cases/detail.html', {
        'case': case,
        'hearings': case.hearings.prefetch_related('panel_members').all(),
        'audit_logs': case.audit_logs.select_related('user').all(),
        'can_schedule': can_schedule,
        'can_verdict': can_verdict,
    })


@login_required
@permission_required('cases.change_case', raise_exception=True)
def case_investigate(request, pk):
    case = get_object_or_404(Case, pk=pk)
    if case.status != Case.Status.REPORTED:
        messages.warning(request, 'Only reported cases can be moved to investigation.')
    else:
        old = case.status
        case.status = Case.Status.INVESTIGATION
        case.save(update_fields=['status', 'updated_at'])
        _audit(case, AuditLog.Action.UPDATE, {'status': {'from': old, 'to': case.status}})
        messages.success(request, f'{case.case_id} is now under investigation.')
    return redirect('case_detail', case.pk)


@login_required
@permission_required('cases.add_hearing', raise_exception=True)
def hearing_create(request, pk):
    case = get_object_or_404(Case, pk=pk)
    if case.status == Case.Status.RESOLVED:
        messages.error(request, 'A resolved case cannot have a new hearing scheduled.')
        return redirect('case_detail', pk)
    form = HearingForm(request.POST or None)
    if form.is_valid():
        hearing = form.save(commit=False)
        hearing.case = case
        hearing.save()
        form.save_m2m()
        old = case.status
        case.status = Case.Status.HEARING
        case.save(update_fields=['status', 'updated_at'])
        _audit(case, AuditLog.Action.UPDATE, {'status': {'from': old, 'to': case.status}, 'hearing_id': hearing.pk})
        messages.success(request, 'Hearing scheduled and panel assigned.')
        return redirect('case_detail', pk)
    return render(request, 'cases/form.html', {'form': form, 'title': f'Schedule Hearing — {case.case_id}'})


@login_required
@permission_required('cases.change_case', raise_exception=True)
def verdict_create(request, pk):
    case = get_object_or_404(Case, pk=pk)
    if case.status != Case.Status.HEARING or not case.hearings.filter(panel_members=request.user).exists():
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    if hasattr(case, 'sanction'):
        messages.info(request, 'This case already has a final sanction.')
        return redirect('case_detail', pk)
    form = SanctionForm(request.POST or None, case=case)
    if form.is_valid():
        with transaction.atomic():
            old = case.status
            case.status = Case.Status.RESOLVED
            case.save(update_fields=['status', 'updated_at'])
            sanction = form.save(commit=False)
            sanction.case = case
            sanction.recorded_by = request.user
            sanction.save()
            _audit(case, AuditLog.Action.UPDATE, {'status': {'from': old, 'to': case.status}, 'sanction_id': sanction.pk, 'penalty': sanction.penalty_type})
        messages.success(request, f'{case.case_id} has been resolved.')
        return redirect('case_detail', pk)
    return render(request, 'cases/form.html', {'form': form, 'title': f'Record Verdict — {case.case_id}'})


@login_required
@permission_required('cases.export_case', raise_exception=True)
def case_export(request, pk):
    case = get_object_or_404(Case.objects.select_related('student', 'offence', 'reported_by'), pk=pk)
    if not _can_view_case(request.user, case):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    response = HttpResponse(content_type='text/plain; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{case.case_id}.txt"'
    lines = [
        'FEDERAL UNIVERSITY GASHUA — DISCIPLINARY CASE REPORT',
        f'Case ID: {case.case_id}', f'Student: {case.student.full_name}', f'Matric No: {case.student.matric_no}',
        f'Department: {case.student.department}', f'Level: {case.student.level}', f'Offence: {case.offence.title}',
        f'Category: {case.offence.category}', f'Severity: {case.offence.severity_level}', f'Session: {case.session}',
        f'Reported date: {case.reported_date}', f'Status: {case.get_status_display()}', f'Reported by: {case.reported_by}',
        '', 'Description:', case.description,
    ]
    for hearing in case.hearings.prefetch_related('panel_members').all():
        panel = ', '.join(str(member) for member in hearing.panel_members.all())
        lines.extend(['', f'Hearing: {hearing.scheduled_date}', f'Venue: {hearing.venue}', f'Panel: {panel}', f'Notes: {hearing.notes}'])
    if hasattr(case, 'sanction'):
        lines.extend(['', f'Verdict: {case.sanction.verdict}', f'Penalty: {case.sanction.get_penalty_type_display()}', f'Recorded by: {case.sanction.recorded_by}', f'Recorded at: {case.sanction.recorded_at}'])
    return response
