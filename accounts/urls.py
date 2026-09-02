from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import path
from cases.models import Case
from students.models import Student


@login_required
def dashboard(request):
    context = {
        'student_count': Student.objects.count(),
        'case_count': Case.objects.count(),
        'open_cases': Case.objects.exclude(status=Case.Status.RESOLVED).count(),
        'resolved_cases': Case.objects.filter(status=Case.Status.RESOLVED).count(),
        'recent_cases': Case.objects.select_related('student', 'offence').order_by('-created_at')[:8],
    }
    return render(request, 'accounts/dashboard.html', context)


urlpatterns = [path('', dashboard, name='dashboard')]
