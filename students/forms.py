from django import forms
from .models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['matric_no', 'full_name', 'department', 'level']
        widgets = {field: forms.TextInput(attrs={'class': 'form-control'}) for field in fields}

    def clean_matric_no(self):
        return self.cleaned_data['matric_no'].strip().upper()
