from django.shortcuts import render, redirect
from .forms import AppointmentForm
from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.utils.dateparse import parse_date

from .models import Appointment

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

    selected_date = parse_date(
        request.GET.get('date', '')
    ) or today

    view_mode = request.GET.get('view', 'day')

    status_filter = request.GET.get('status', '')

    # Calculate daily or weekly date range.

    if view_mode == 'week':

        start_date = selected_date - timedelta(
            days=selected_date.weekday()
        )

        end_date = start_date + timedelta(days=6)

    else:

        view_mode = 'day'

        start_date = selected_date
        end_date = selected_date

    # Retrieve appointments.

    appointments = Appointment.objects.filter(
        appointment_date__range=(start_date, end_date)
    )

    # Apply status filtering.

    valid_statuses = dict(Appointment.STATUS_CHOICES)

    if status_filter in valid_statuses:
        appointments = appointments.filter(
            status=status_filter
        )
    else:
        status_filter = ''

    appointments = appointments.order_by(
        'appointment_date',
        'appointment_time'
    )

    context = {
        'appointments': appointments,
        'selected_date': selected_date,
        'start_date': start_date,
        'end_date': end_date,
        'view_mode': view_mode,
        'status_filter': status_filter,
        'status_choices': Appointment.STATUS_CHOICES,
        'appointment_count': appointments.count(),
    }

    return render(
        request,
        'website/appointment_dashboard.html',
        context
    )
