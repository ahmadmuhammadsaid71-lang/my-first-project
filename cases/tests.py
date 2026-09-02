from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import AuditLog, Case, Offence, Sanction
from students.models import Student

User = get_user_model()


class CaseWorkflowTests(TestCase):
    def setUp(self):
        self.officer = User.objects.create_user(username='officer', password='StrongPass123!', role=User.Roles.OFFICER)
        self.committee = User.objects.create_user(username='committee', password='StrongPass123!', role=User.Roles.COMMITTEE)
        self.student = Student.objects.create(matric_no='FUG/001', full_name='Test Student', department='Science', level='300')
        self.offence = Offence.objects.create(title='Test Offence', category='Test', severity_level=2)
        self.case = Case.objects.create(student=self.student, offence=self.offence, description='Test', reported_date=date.today(), session='2025/2026', reported_by=self.officer)

    def test_case_requires_student_and_offence(self):
        self.assertEqual(Case.objects.filter(pk=self.case.pk).count(), 1)
        self.assertEqual(self.case.status, Case.Status.REPORTED)

    def test_officer_can_view_case(self):
        self.client.force_login(self.officer)
        response = self.client.get(reverse('case_detail', args=[self.case.pk]))
        self.assertEqual(response.status_code, 200)

    def test_committee_cannot_view_unassigned_case(self):
        self.client.force_login(self.committee)
        response = self.client.get(reverse('case_detail', args=[self.case.pk]))
        self.assertEqual(response.status_code, 403)

    def test_audit_log_created_for_case_creation_view(self):
        self.client.force_login(self.officer)
        response = self.client.post(reverse('case_create'), {
            'student': self.student.pk,
            'offence': self.offence.pk,
            'description': 'Another case',
            'reported_date': date.today().isoformat(),
            'session': '2025/2026',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(AuditLog.objects.filter(action=AuditLog.Action.CREATE).exists())

    def test_sanction_clean_requires_resolved_case(self):
        sanction = Sanction(case=self.case, verdict='Not yet', penalty_type=Sanction.Penalty.WARNING, recorded_by=self.committee)
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            sanction.full_clean()
