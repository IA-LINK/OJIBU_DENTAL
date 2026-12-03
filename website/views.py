from django.shortcuts import render, get_object_or_404, redirect
from .forms import AppointmentForm
from datetime import timedelta

from django.contrib import messages
from django.views.decorators.http import require_POST

from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.utils.dateparse import parse_date

from .models import Appointment
from .notifications import send_appointment_notification
from django.core.paginator import Paginator
from django.db.models import Q


def home(request):
    """Display the OJIBU DENTAL CLINIC homepage."""
    return render(request, 'website/home.html')


def about(request):
    """Display the dentist's professional profile."""
    return render(request, 'website/about.html')


def appointment(request):

    if request.method == 'POST':

        form = AppointmentForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect('appointment_success')

    else:
        form = AppointmentForm()

    return render(request, 'website/appointment.html', {
        'form': form
    })


def appointment_success(request):

    return render(
        request,
        'website/appointment_success.html'
    )



@staff_member_required
def appointment_dashboard(request):

    today = timezone.localdate()

    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    # Search appointments
    search_query = request.GET.get('search', '').strip()

    appointments = Appointment.objects.all().order_by(
        '-appointment_date',
        '-appointment_time'
    )

    if search_query:
        appointments = appointments.filter(
            Q(full_name__icontains=search_query) |
            Q(phone_number__icontains=search_query)
        )

    # Filter by status
    status_filter = request.GET.get('status', '')

    if status_filter in [
        'Pending',
        'Approved',
        'Cancelled',
        'Completed'
    ]:
        appointments = appointments.filter(
            status=status_filter
        )

    # Pagination
    paginator = Paginator(appointments, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    # Daily appointments
    daily_appointments = Appointment.objects.filter(
        appointment_date=today
    ).order_by('appointment_time')

    # Weekly appointments
    weekly_appointments = Appointment.objects.filter(
        appointment_date__range=[
            start_of_week,
            end_of_week
        ]
    ).order_by('appointment_date', 'appointment_time')

    context = {
        'today': today,
        'start_of_week': start_of_week,
        'end_of_week': end_of_week,

        'daily_appointments': daily_appointments,
        'weekly_appointments': weekly_appointments,

        'total_appointments': Appointment.objects.count(),

        'pending_appointments': Appointment.objects.filter(
            status='Pending'
        ).count(),

        'approved_appointments': Appointment.objects.filter(
            status='Approved'
        ).count(),

        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }

    return render(
        request,
        'website/appointment_dashboard.html',
        context
    )


def appointment(request):

    if request.method == 'POST':

        form = AppointmentForm(request.POST)

        if form.is_valid():

            appointment_record = form.save()

            send_appointment_notification(
                appointment_record,
                'received'
            )

            return redirect('appointment_success')

    else:

        form = AppointmentForm()

    return render(
        request,
        'website/appointment.html',
        {'form': form}
    )


@staff_member_required
@require_POST
def update_appointment_status(request, appointment_id):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    new_status = request.POST.get('status')

    allowed_statuses = [
        'Approved',
        'Cancelled',
        'Completed',
    ]

    if new_status in allowed_statuses:
        appointment.status = new_status
        appointment.save(update_fields=['status'])

        messages.success(
            request,
            f'Appointment successfully marked as {new_status}.'
        )
    else:
        messages.error(
            request,
            'Invalid appointment status.'
        )

    return redirect('appointment_dashboard')
