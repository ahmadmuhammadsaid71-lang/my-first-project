from django.contrib.auth.models import AbstractUser
from django.db import models


class StaffUser(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        OFFICER = 'OFFICER', 'Disciplinary Officer'
        COMMITTEE = 'COMMITTEE', 'Committee Member'

    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.OFFICER)
    department = models.CharField(max_length=150, blank=True)

    def save(self, *args, **kwargs):
        self.is_staff = self.is_staff or self.role == self.Roles.ADMIN
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_full_name() or self.username
