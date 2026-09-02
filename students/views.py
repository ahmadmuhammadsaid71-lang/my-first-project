from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import StudentForm
from .models import Student


@login_required
@permission_required('students.view_student', raise_exception=True)
def student_list(request):
    query = request.GET.get('q', '').strip()
    students = Student.objects.all()
    if query:
        students = students.filter(Q(matric_no__icontains=query) | Q(full_name__icontains=query) | Q(department__icontains=query))
    return render(request, 'students/list.html', {'students': students, 'query': query})


@login_required
@permission_required('students.view_student', raise_exception=True)
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    cases = student.cases.select_related('offence').prefetch_related('hearings', 'sanction').order_by('-reported_date')
    return render(request, 'students/detail.html', {'student': student, 'cases': cases})


@login_required
@permission_required('students.add_student', raise_exception=True)
def student_create(request):
    form = StudentForm(request.POST or None)
    if form.is_valid():
        student = form.save()
        messages.success(request, 'Student record created.')
        return redirect('student_detail', student.pk)
    return render(request, 'students/form.html', {'form': form, 'title': 'Register Student'})
