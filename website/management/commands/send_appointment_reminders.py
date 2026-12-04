
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from website.models import Appointment


class Command(BaseCommand):

    help = 'Send reminders for upcoming dental appointments.'

    def handle(self, *args, **options):

        tomorrow = timezone.localdate() + timedelta(days=1)

        appointments = Appointment.objects.filter(
            appointment_date=tomorrow,
            status='Approved',
            reminder_sent=False
        )

        sent_count = 0
        failed_count = 0

        for appointment in appointments:

            try:
                send_mail(
                    subject='Dental Appointment Reminder - OJIBU DENTAL CLINIC',

                    message=f"""
Dear {appointment.full_name},

This is a friendly reminder of your upcoming dental appointment.

Date: {appointment.appointment_date}
Time: {appointment.appointment_time}

We look forward to seeing you.

Regards,
OJIBU DENTAL CLINIC
""",

                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[appointment.email],
                    fail_silently=False,
                )

                appointment.reminder_sent = True
                appointment.reminder_sent_at = timezone.now()

                appointment.save(
                    update_fields=[
                        'reminder_sent',
                        'reminder_sent_at'
                    ]
                )

                sent_count += 1

            except Exception as error:

                failed_count += 1

                self.stdout.write(
                    self.style.ERROR(
                        f'Failed for appointment {appointment.pk}: {error}'
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'{sent_count} reminders sent successfully.'
            )
        )

        self.stdout.write(
            self.style.WARNING(
                f'{failed_count} reminders failed.'
            )
        )
