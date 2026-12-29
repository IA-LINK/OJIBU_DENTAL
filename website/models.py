
import uuid

from django.db import models


class Patient(models.Model):

    patient_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    full_name = models.CharField(max_length=150)

    email = models.EmailField(blank=True)

    phone = models.CharField(max_length=20)

    date_of_birth = models.DateField(
        null=True,
        blank=True
    )

    address = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name} - {self.patient_id}"

    class Meta:
        ordering = ["full_name"]


class MedicalHistory(models.Model):

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="medical_histories"
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    recorded_by = models.CharField(
        max_length=150,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.patient.full_name} - {self.title}"

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Patient Medical History"
        verbose_name_plural = "Patient Medical Histories"


class Appointment(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Cancelled', 'Cancelled'),
        ('Completed', 'Completed'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointments"
    )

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
