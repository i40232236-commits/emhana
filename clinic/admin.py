from django.contrib import admin
from .models import Doctor, Patient, Appointment


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'specialty', 'phone']
    list_filter = ['specialty']
    search_fields = ['user__first_name', 'user__last_name']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'iin', 'birth_date', 'phone']
    search_fields = ['last_name', 'first_name', 'iin']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'date', 'status']
    list_filter = ['status', 'date', 'doctor__specialty']
    search_fields = ['patient__iin', 'patient__last_name']
    date_hierarchy = 'date'
