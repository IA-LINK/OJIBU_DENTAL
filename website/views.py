from django.shortcuts import render


def home(request):
    """Display the OJIBU DENTAL CLINIC homepage."""
    return render(request, 'website/home.html')


def about(request):
    """Display the dentist's professional profile."""
    return render(request, 'website/about.html')