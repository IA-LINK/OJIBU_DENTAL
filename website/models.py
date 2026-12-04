
from django.db import models


class Appointment(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Cancelled', 'Cancelled'),
        ('Completed', 'Completed'),
    ]

    full_name = models.CharField(max_length=150)

    phone_number = models.CharField(max_length=20)

    email = models.EmailField()

    appointment_date = models.DateField()

    appointment_time = models.TimeField()

    message = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    reminder_sent = models.BooleanField(default=False)
    
    reminder_sent_at = models.DateTimeField(
    null=True,
    blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.appointment_date}"

    class Meta:
        ordering = ['appointment_date', 'appointment_time']
        verbose_name = 'Patient Appointment'
        verbose_name_plural = 'Patient Appointments'
