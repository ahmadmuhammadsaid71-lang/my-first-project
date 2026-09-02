from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from datetime import date
from students.models import Student
from cases.models import Offence, Case

User = get_user_model()

class Command(BaseCommand):
    help = 'Create non-identifying sample data for demonstration/testing.'

    def handle(self, *args, **kwargs):
        for name, role in [('admin', User.Roles.ADMIN), ('officer', User.Roles.OFFICER), ('committee', User.Roles.COMMITTEE)]:
            user, created = User.objects.get_or_create(username=name, defaults={'role': role, 'first_name': name.title()})
            user.role = role
            user.set_password('ChangeMe123!')
            user.save()
        student, _ = Student.objects.get_or_create(matric_no='FUG/DEMO/001', defaults={'full_name':'Demo Student','department':'Computer Science','level':'300'})
        offence, _ = Offence.objects.get_or_create(title='Examination Misconduct', defaults={'category':'Academic','severity_level':3})
        case, created = Case.objects.get_or_create(student=student, offence=offence, session='2025/2026', defaults={'description':'Non-identifying demonstration record.','reported_date':date.today(),'reported_by':User.objects.get(username='officer')})
        self.stdout.write(self.style.SUCCESS('Demo data ready. Demo passwords: ChangeMe123! — change them immediately.'))
