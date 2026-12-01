from django.shortcuts import render


def home(request):
    """Display the OJIBU DENTAL CLINIC homepage."""
    return render(request, 'website/home.html')
