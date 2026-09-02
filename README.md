# Federal University Gashua — Student Disciplinary Records System

A Django 5.x prototype implementing the project requirements in Chapter Three and the implementation choices in Chapter Four.

## Implemented requirements

- FR1: Staff accounts, roles and role-based permissions.
- FR2: Case registration with student, offence, date, description and session.
- FR3: Student search and complete case history.
- FR4: Hearing scheduling and committee panel assignment.
- FR5: Assigned committee members can record verdicts and sanctions.
- FR6: Reported → Investigation → Hearing Scheduled → Resolved workflow.
- FR7: Reports by status, offence, department and session.
- FR8: Audit trail for case creation and workflow modifications.
- FR9: Django Groups/permissions and protected views.
- FR10: Printable/file-ready text export for individual cases.

## Stack

- Python 3.11+
- Django 5.x
- SQLite for development
- PostgreSQL for production
- Bootstrap 5

## Setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_roles
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

For a non-identifying demo dataset:

```bash
python manage.py seed_demo
```

Demo users: `admin`, `officer`, `committee` with password `ChangeMe123!`. Change these immediately if used.

## Production

Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, and `DATABASE_URL` for PostgreSQL. Deploy behind HTTPS and configure backups and operational monitoring before using real confidential records.

The project documentation states that the prototype should use structurally realistic, non-identifying sample data because actual disciplinary records are confidential. Do not load real student records into a development environment.
