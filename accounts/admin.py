from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import StaffUser


@admin.register(StaffUser)
class StaffUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Staff details', {'fields': ('role', 'department')}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Staff details', {'fields': ('role', 'department')}),)
    list_display = ('username', 'get_full_name', 'role', 'department', 'is_active')
    list_filter = ('role', 'is_active', 'department')
