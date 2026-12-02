from django.shortcuts import render, redirect
from .forms import AppointmentForm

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
