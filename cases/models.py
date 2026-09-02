from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Offence(models.Model):
    title = models.CharField(max_length=200, unique=True)
    category = models.CharField(max_length=100)
    severity_level = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class Case(models.Model):
    class Status(models.TextChoices):
        REPORTED = 'REPORTED', 'Reported'
        INVESTIGATION = 'INVESTIGATION', 'Under Investigation'
        HEARING = 'HEARING', 'Hearing Scheduled'
        RESOLVED = 'RESOLVED', 'Resolved'

    case_id = models.CharField(max_length=30, unique=True, editable=False)
    student = models.ForeignKey('students.Student', on_delete=models.PROTECT, related_name='cases')
    offence = models.ForeignKey(Offence, on_delete=models.PROTECT, related_name='cases')
    description = models.TextField()
    reported_date = models.DateField()
    session = models.CharField(max_length=30)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REPORTED, db_index=True)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='reported_cases')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-reported_date', '-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['session']),
            models.Index(fields=['reported_date']),
            models.Index(fields=['student', 'status']),
        ]
        permissions = [('export_case', 'Can export case reports')]

    def save(self, *args, **kwargs):
        if not self.case_id:
            super().save(*args, **kwargs)
            self.case_id = f'CASE-{self.pk:06d}'
            return super().save(update_fields=['case_id'])
        return super().save(*args, **kwargs)

    def clean(self):
        if self.status == self.Status.RESOLVED and not hasattr(self, 'sanction'):
            raise ValidationError('A resolved case must have a sanction record.')

    def __str__(self):
        return self.case_id


class Hearing(models.Model):
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='hearings')
    scheduled_date = models.DateTimeField()
    venue = models.CharField(max_length=200)
    panel_members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='assigned_hearings', blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_date']

    def __str__(self):
        return f'{self.case.case_id} - {self.scheduled_date:%Y-%m-%d %H:%M}'


class Sanction(models.Model):
    class Penalty(models.TextChoices):
        WARNING = 'WARNING', 'Warning'
        PROBATION = 'PROBATION', 'Disciplinary Probation'
        SUSPENSION = 'SUSPENSION', 'Suspension'
        EXPULSION = 'EXPULSION', 'Expulsion'
        RESTITUTION = 'RESTITUTION', 'Restitution'
        COMMUNITY_SERVICE = 'COMMUNITY_SERVICE', 'Community Service'

    case = models.OneToOneField(Case, on_delete=models.CASCADE, related_name='sanction')
    verdict = models.TextField()
    penalty_type = models.CharField(max_length=30, choices=Penalty.choices)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.case.status != Case.Status.RESOLVED:
            raise ValidationError('A sanction can only be recorded for a resolved case.')


class AuditLog(models.Model):
    class Action(models.TextChoices):
        CREATE = 'CREATE', 'Create'
        UPDATE = 'UPDATE', 'Update'

    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='audit_logs')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=10, choices=Action.choices)
    changes = models.JSONField(default=dict)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
