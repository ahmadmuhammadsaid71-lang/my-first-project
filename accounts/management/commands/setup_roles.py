from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from cases.models import Case, Hearing, Sanction
from students.models import Student


class Command(BaseCommand):
    help = 'Create the Admin, Officer and Committee groups with least-privilege permissions.'

    def handle(self, *args, **options):
        groups = {
            'Admin': [
                (Student, 'view_student'), (Student, 'add_student'), (Student, 'change_student'), (Student, 'delete_student'),
                (Case, 'view_case'), (Case, 'add_case'), (Case, 'change_case'), (Case, 'delete_case'),
                (Hearing, 'view_hearing'), (Hearing, 'add_hearing'), (Hearing, 'change_hearing'),
                (Sanction, 'view_sanction'), (Sanction, 'add_sanction'), (Sanction, 'change_sanction'),
            ],
            'Officer': [
                (Student, 'view_student'), (Student, 'add_student'), (Student, 'change_student'),
                (Case, 'view_case'), (Case, 'add_case'), (Case, 'change_case'), (Case, 'export_case'),
                (Hearing, 'view_hearing'), (Hearing, 'add_hearing'), (Hearing, 'change_hearing'),
            ],
            'Committee': [
                (Student, 'view_student'), (Case, 'view_case'), (Case, 'change_case'), (Case, 'export_case'),
                (Hearing, 'view_hearing'), (Sanction, 'view_sanction'), (Sanction, 'add_sanction'), (Sanction, 'change_sanction'),
            ],
        }
        for name, requested in groups.items():
            group, _ = Group.objects.get_or_create(name=name)
            perms = []
            for model, codename in requested:
                ct = ContentType.objects.get_for_model(model)
                perms.append(Permission.objects.get(content_type=ct, codename=codename))
            group.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f'Configured {name} group.'))
