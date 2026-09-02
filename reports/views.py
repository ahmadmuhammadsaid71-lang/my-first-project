from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count
from django.shortcuts import render
from cases.models import Case
from students.models import Student


@login_required
@permission_required('cases.view_case', raise_exception=True)
def dashboard(request):
    cases = Case.objects.select_related('student', 'offence')
    by_status = list(cases.values('status').annotate(total=Count('id')).order_by('status'))
    by_offence = list(cases.values('offence__title').annotate(total=Count('id')).order_by('-total'))
    by_department = list(cases.values('student__department').annotate(total=Count('id')).order_by('-total'))
    by_session = list(cases.values('session').annotate(total=Count('id')).order_by('-session'))
    context = {
        'total_cases': cases.count(),
        'total_students': Student.objects.count(),
        'by_status': by_status,
        'by_offence': by_offence,
        'by_department': by_department,
        'by_session': by_session,
    }
    return render(request, 'reports/dashboard.html', context)
