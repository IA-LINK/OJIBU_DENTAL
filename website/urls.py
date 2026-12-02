
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),


    path(
        'appointment/',
        views.appointment,
        name='appointment'
    ),

    path(
        'appointment/success/',
        views.appointment_success,
        name='appointment_success'
    ),
    
    path(
    'staff/appointments/',
    views.appointment_dashboard,
    name='appointment_dashboard'
    ),
]
