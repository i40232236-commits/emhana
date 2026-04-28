from django import forms
from .models import Appointment, Patient, Doctor


class AppointmentForm(forms.ModelForm):
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Дата приёма'
    )

    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'date', 'status', 'notes']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'patient': 'Пациент',
            'doctor': 'Врач',
            'status': 'Статус',
            'notes': 'Примечания',
        }


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['iin', 'first_name', 'last_name', 'birth_date', 'phone', 'address']
        widgets = {
            'iin': forms.TextInput(attrs={'class': 'form-control', 'maxlength': 12}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
