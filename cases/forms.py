from django import forms
from django.contrib.auth import get_user_model
from .models import Case, Hearing, Offence, Sanction

User = get_user_model()


class CaseForm(forms.ModelForm):
    class Meta:
        model = Case
        fields = ['student', 'offence', 'description', 'reported_date', 'session']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'offence': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'reported_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'session': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2025/2026'}),
        }


class HearingForm(forms.ModelForm):
    panel_members = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(role=User.Roles.COMMITTEE, is_active=True),
        required=True,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': 6}),
    )

    class Meta:
        model = Hearing
        fields = ['scheduled_date', 'venue', 'panel_members', 'notes']
        widgets = {
            'scheduled_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'venue': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class SanctionForm(forms.ModelForm):
    class Meta:
        model = Sanction
        fields = ['verdict', 'penalty_type']
        widgets = {
            'verdict': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'penalty_type': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, case=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.case = case

    def clean(self):
        cleaned = super().clean()
        if self.case and self.case.status != Case.Status.HEARING:
            raise forms.ValidationError('A verdict can only be recorded after a hearing is scheduled.')
        return cleaned
