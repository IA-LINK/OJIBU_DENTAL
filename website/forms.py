
from datetime import datetime, timedelta

from django import forms
from django.utils import timezone

from .models import Appointment, Patient, MedicalHistory


class AppointmentForm(forms.ModelForm):

    class Meta:
        model = Appointment

        fields = [
            'full_name',
            'phone_number',
            'email',
            'appointment_date',
            'appointment_time',
            'message',
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your full name'
            }),

            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address'
            }),

            'appointment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'appointment_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),

            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Briefly describe your appointment request',
                'rows': 4
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        appointment_date = cleaned_data.get('appointment_date')
        appointment_time = cleaned_data.get('appointment_time')

        if not appointment_date or not appointment_time:
            return cleaned_data

        requested_datetime = datetime.combine(
            appointment_date,
            appointment_time
        )

        current_datetime = timezone.localtime().replace(
            tzinfo=None
        )

        # Reject appointments in the past.
        if requested_datetime <= current_datetime:
            raise forms.ValidationError(
                'Please select a future appointment date and time.'
            )

        # Clinic working hours.
        # Monday to Friday: 9 AM to 5 PM.
        # Saturday: 9 AM to 1 PM.
        # Sunday: Closed.

        weekday = appointment_date.weekday()

        opening_time = datetime.strptime(
            '09:00', '%H:%M'
        ).time()

        if weekday <= 4:
            closing_time = datetime.strptime(
                '17:00', '%H:%M'
            ).time()

        elif weekday == 5:
            closing_time = datetime.strptime(
                '13:00', '%H:%M'
            ).time()

        else:
            raise forms.ValidationError(
                'The clinic is closed on Sundays.'
            )

        # Each appointment lasts 30 minutes.
        appointment_end = (
            requested_datetime + timedelta(minutes=30)
        )

        if (
            appointment_time < opening_time
            or appointment_end.time() > closing_time
            or appointment_end.date() != appointment_date
        ):
            raise forms.ValidationError(
                'Please select a time within the clinic working hours.'
            )

        # Check existing pending and approved appointments.
        existing_appointments = Appointment.objects.filter(
            appointment_date=appointment_date,
            status__in=['Pending', 'Approved']
        )

        if self.instance.pk:
            existing_appointments = existing_appointments.exclude(
                pk=self.instance.pk
            )

        for existing in existing_appointments:

            existing_start = datetime.combine(
                existing.appointment_date,
                existing.appointment_time
            )

            existing_end = (
                existing_start + timedelta(minutes=30)
            )

            if (
                requested_datetime < existing_end
                and appointment_end > existing_start
            ):
                raise forms.ValidationError(
                    'This appointment time is already reserved. '
                    'Please choose another time.'
                )

        return cleaned_data


class PatientRegistrationForm(forms.ModelForm):

    class Meta:
        model = Patient

        fields = [
            'full_name',
            'email',
            'phone',
            'date_of_birth',
            'address',
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Enter patient's full name"
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),

            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number'
            }),

            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter residential address'
            }),
        }


class PatientProfileForm(forms.ModelForm):

    class Meta:
        model = Patient

        fields = [
            'full_name',
            'email',
            'phone',
            'date_of_birth',
            'address',
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Enter patient's full name"
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),

            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number'
            }),

            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter residential address'
            }),
        }

class MedicalHistoryForm(forms.ModelForm):

    class Meta:
        model = MedicalHistory
        fields = [
            'title',
            'description',
            'recorded_by',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter medical record title',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Enter medical history details',
            }),

            'recorded_by': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Staff name',
            }),
        }
