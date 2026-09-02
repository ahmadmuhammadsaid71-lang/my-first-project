from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('matric_no', 'full_name', 'department', 'level')
    search_fields = ('matric_no', 'full_name', 'department')
