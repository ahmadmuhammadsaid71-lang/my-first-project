from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_save
from django.dispatch import receiver

from cases.models import Case, Hearing, Sanction
from students.models import Student

from .models import StaffUser


ROLE_PERMISSIONS = {
    'ADMIN': [
        (Student, 'view_student'), (Student, 'add_student'), (Student, 'change_student'), (Student, 'delete_student'),
        (Case, 'view_case'), (Case, 'add_case'), (Case, 'change_case'), (Case, 'delete_case'),
        (Hearing, 'view_hearing'), (Hearing, 'add_hearing'), (Hearing, 'change_hearing'),
        (Sanction, 'view_sanction'), (Sanction, 'add_sanction'), (Sanction, 'change_sanction'),
    ],
    'OFFICER': [
        (Student, 'view_student'), (Student, 'add_student'), (Student, 'change_student'),
        (Case, 'view_case'), (Case, 'add_case'), (Case, 'change_case'), (Case, 'export_case'),
        (Hearing, 'view_hearing'), (Hearing, 'add_hearing'), (Hearing, 'change_hearing'),
    ],
    'COMMITTEE': [
        (Student, 'view_student'),
        (Case, 'view_case'), (Case, 'change_case'), (Case, 'export_case'),
        (Hearing, 'view_hearing'),
        (Sanction, 'view_sanction'), (Sanction, 'add_sanction'), (Sanction, 'change_sanction'),
    ],
}


@receiver(post_save, sender=StaffUser)
def sync_role_group(sender, instance, **kwargs):
    if instance.is_superuser:
        return
    group_name = {'ADMIN': 'Admin', 'OFFICER': 'Officer', 'COMMITTEE': 'Committee'}.get(instance.role)
    if not group_name:
        return
    group, _ = Group.objects.get_or_create(name=group_name)
    requested = ROLE_PERMISSIONS.get(instance.role, [])
    if requested:
        perms = []
        for model, codename in requested:
            ct = ContentType.objects.get_for_model(model)
            perms.append(Permission.objects.get(content_type=ct, codename=codename))
        group.permissions.set(perms)
    instance.groups.set([group])
