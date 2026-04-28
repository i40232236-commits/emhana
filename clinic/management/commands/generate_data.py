from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker
import random
from clinic.models import Patient, Doctor, Appointment

fake = Faker('ru_RU')

SPECIALTIES = [
    'Терапевт', 'Кардиолог', 'Невролог',
    'Хирург', 'Педиатр', 'Офтальмолог',
    'Стоматолог', 'Гинеколог',
]
STATUSES = ['completed', 'pending', 'cancelled']
STATUS_WEIGHTS = [0.6, 0.3, 0.1]


class Command(BaseCommand):
    help = 'Генерирует тестовые данные с библиотекой Faker'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=1000,
            help='Количество приёмов для генерации (по умолчанию 1000)'
        )
        parser.add_argument(
            '--doctors',
            type=int,
            default=20,
            help='Количество врачей (по умолчанию 20)'
        )

    def handle(self, *args, **options):
        count = options['count']
        doctors_count = options['doctors']

        self.stdout.write(self.style.HTTP_INFO(
            f'Запуск генерации: {doctors_count} врачей, {count} приёмов...'
        ))

        # --- Создаём врачей ---
        doctors = list(Doctor.objects.all())
        created_doctors = 0
        for _ in range(doctors_count):
            username = fake.user_name() + str(random.randint(100, 9999))
            while User.objects.filter(username=username).exists():
                username = fake.user_name() + str(random.randint(100, 9999))

            user = User.objects.create_user(
                username=username,
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                password='pass1234',
            )
            doc = Doctor.objects.create(
                user=user,
                specialty=random.choice(SPECIALTIES),
                phone=fake.phone_number(),
            )
            doctors.append(doc)
            created_doctors += 1

        self.stdout.write(f'  Создано врачей: {created_doctors}')

        # --- Создаём пациентов и приёмы ---
        created_patients = 0
        created_appointments = 0

        for i in range(count):
            # Генерируем уникальный ИИН (12 цифр)
            iin = fake.numerify(text='############')
            while Patient.objects.filter(iin=iin).exists():
                iin = fake.numerify(text='############')

            patient = Patient.objects.create(
                iin=iin,
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                birth_date=fake.date_of_birth(minimum_age=1, maximum_age=90),
                phone=fake.phone_number(),
                address=fake.address(),
            )
            created_patients += 1

            # Каждому пациенту 1–3 приёма
            for _ in range(random.randint(1, 3)):
                Appointment.objects.create(
                    patient=patient,
                    doctor=random.choice(doctors),
                    date=fake.date_between(start_date='-1y', end_date='today'),
                    status=random.choices(STATUSES, weights=STATUS_WEIGHTS)[0],
                    notes=fake.sentence(nb_words=8),
                )
                created_appointments += 1

            # Прогресс каждые 100 записей
            if (i + 1) % 100 == 0:
                self.stdout.write(f'  Обработано: {i + 1}/{count}')

        self.stdout.write(self.style.SUCCESS(
            f'\nГотово!\n'
            f'  Врачей создано:     {created_doctors}\n'
            f'  Пациентов создано:  {created_patients}\n'
            f'  Приёмов создано:    {created_appointments}\n'
        ))
