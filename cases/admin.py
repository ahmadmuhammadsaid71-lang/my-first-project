from django.contrib import admin
from .models import AuditLog, Case, Hearing, Offence, Sanction

@admin.register(Offence)
class OffenceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'severity_level')
    search_fields = ('title', 'category')

@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ('case_id', 'student', 'offence', 'status', 'session', 'reported_date', 'reported_by')
    list_filter = ('status', 'session', 'offence__category')
    search_fields = ('case_id', 'student__matric_no', 'student__full_name')
    readonly_fields = ('case_id', 'created_at', 'updated_at')
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Hearing)
class HearingAdmin(admin.ModelAdmin):
    list_display = ('case', 'scheduled_date', 'venue')

@admin.register(Sanction)
class SanctionAdmin(admin.ModelAdmin):
    list_display = ('case', 'penalty_type', 'recorded_by', 'recorded_at')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('case', 'user', 'action', 'timestamp')
    readonly_fields = ('case', 'user', 'action', 'changes', 'timestamp')
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
