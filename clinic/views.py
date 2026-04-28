from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.db.models import Count
from django.utils import timezone
import json

from .models import Doctor, Patient, Appointment
from .forms import AppointmentForm, PatientForm


@login_required
def dashboard(request):
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    today_appointments = Appointment.objects.filter(
        date=timezone.localdate()
    ).count()

    # Данные для линейного графика — приёмы по месяцам (последние 6)
    from django.db.models.functions import TruncMonth
    from datetime import date
    monthly = (
        Appointment.objects
        .filter(date__gte=date(date.today().year, 1, 1))
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    chart_labels = [item['month'].strftime('%b') for item in monthly]
    chart_data = [item['count'] for item in monthly]

    # Данные для Doughnut chart — статусы
    status_data = (
        Appointment.objects
        .values('status')
        .annotate(count=Count('id'))
        .order_by('status')
    )
    status_map = {'completed': 'Завершён', 'pending': 'Ожидает', 'cancelled': 'Отменён'}
    status_labels = [status_map.get(item['status'], item['status']) for item in status_data]
    status_counts = [item['count'] for item in status_data]

    # Последние 5 приёмов
    recent_appointments = Appointment.objects.select_related(
        'patient', 'doctor__user'
    ).order_by('-created_at')[:5]

    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'today_appointments': today_appointments,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_counts),
        'recent_appointments': recent_appointments,
    }
    return render(request, 'clinic/dashboard.html', context)


@login_required
def appointments_list(request):
    iin = request.GET.get('iin', '').strip()
    status_filter = request.GET.get('status', '').strip()

    qs = Appointment.objects.select_related(
        'patient', 'doctor__user'
    ).order_by('-date')

    if iin:
        qs = qs.filter(patient__iin__icontains=iin)
    if status_filter:
        qs = qs.filter(status=status_filter)

    # AJAX запрос — возвращаем JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        page_num = request.GET.get('page', 1)
        paginator = Paginator(qs, 20)
        page = paginator.get_page(page_num)
        data = [{
            'id': a.id,
            'patient': str(a.patient.last_name + ' ' + a.patient.first_name),
            'iin': a.patient.iin,
            'doctor': str(a.doctor),
            'date': a.date.strftime('%d.%m.%Y'),
            'status': a.get_status_display(),
            'status_key': a.status,
        } for a in page]
        return JsonResponse({
            'results': data,
            'has_next': page.has_next(),
            'has_previous': page.has_previous(),
            'num_pages': paginator.num_pages,
            'current': page.number,
            'total': paginator.count,
        })

    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'clinic/appointments.html', {
        'page': page,
        'iin': iin,
        'status_filter': status_filter,
    })


@login_required
def appointment_create(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Приём успешно создан.')
            return redirect('appointments_list')
    else:
        form = AppointmentForm()
    return render(request, 'clinic/appointment_form.html', {'form': form, 'title': 'Новый приём'})


@login_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Приём обновлён.')
            return redirect('appointments_list')
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'clinic/appointment_form.html', {'form': form, 'title': 'Редактировать приём'})


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Приём удалён.')
        return redirect('appointments_list')
    return render(request, 'clinic/appointment_confirm_delete.html', {'appointment': appointment})


@login_required
def patients_list(request):
    query = request.GET.get('q', '').strip()
    qs = Patient.objects.all().order_by('last_name')
    if query:
        qs = qs.filter(last_name__icontains=query) | qs.filter(iin__icontains=query)
    paginator = Paginator(qs, 25)
    page = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'clinic/patients.html', {'page': page, 'query': query})


@login_required
def doctors_list(request):
    doctors = Doctor.objects.select_related('user').annotate(
        appt_count=Count('appointments')
    ).order_by('user__last_name')
    return render(request, 'clinic/doctors.html', {'doctors': doctors})
