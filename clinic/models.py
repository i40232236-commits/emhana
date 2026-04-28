from django.db import models
from django.contrib.auth.models import User


class Doctor(models.Model):
    SPECIALTIES = [
        ('Терапевт', 'Терапевт'),
        ('Кардиолог', 'Кардиолог'),
        ('Невролог', 'Невролог'),
        ('Хирург', 'Хирург'),
        ('Педиатр', 'Педиатр'),
        ('Офтальмолог', 'Офтальмолог'),
        ('Стоматолог', 'Стоматолог'),
        ('Гинеколог', 'Гинеколог'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor')
    specialty = models.CharField(max_length=100, choices=SPECIALTIES)
    phone = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'

    def __str__(self):
        return f'{self.user.get_full_name()} ({self.specialty})'


class Patient(models.Model):
    iin = models.CharField(max_length=12, unique=True, verbose_name='ИИН')
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    birth_date = models.DateField(verbose_name='Дата рождения')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    address = models.TextField(blank=True, verbose_name='Адрес')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Пациент'
        verbose_name_plural = 'Пациенты'

    def __str__(self):
        return f'{self.last_name} {self.first_name} ({self.iin})'


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('completed', 'Завершён'),
        ('pending', 'Ожидает'),
        ('cancelled', 'Отменён'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE,
                                related_name='appointments', verbose_name='Пациент')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE,
                               related_name='appointments', verbose_name='Врач')
    date = models.DateField(verbose_name='Дата приёма')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
                              default='pending', verbose_name='Статус')
    notes = models.TextField(blank=True, verbose_name='Примечания')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Приём'
        verbose_name_plural = 'Приёмы'
        ordering = ['-date']

    def __str__(self):
        return f'{self.patient} → {self.doctor} ({self.date})'

    def get_status_display_badge(self):
        badges = {
            'completed': 'success',
            'pending': 'warning',
            'cancelled': 'danger',
        }
        return badges.get(self.status, 'secondary')
