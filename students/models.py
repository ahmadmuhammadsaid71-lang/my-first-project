from django.db import models


class Student(models.Model):
    matric_no = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=200)
    department = models.CharField(max_length=150)
    level = models.CharField(max_length=30)

    class Meta:
        ordering = ['full_name']
        indexes = [models.Index(fields=['matric_no']), models.Index(fields=['department'])]

    def __str__(self):
        return f'{self.full_name} ({self.matric_no})'
