
from django.conf import settings
from django.core.mail import send_mail


def send_appointment_notification(appointment, notification_type):

    subject = ''
    message = ''

    appointment_date = appointment.appointment_date.strftime(
        '%d %B %Y'
    )

    appointment_time = appointment.appointment_time.strftime(
        '%I:%M %p'
    )

    if notification_type == 'received':

        subject = 'Appointment Request Received'

        message = f"""
Dear {appointment.full_name},

Thank you for contacting OJIBU DENTAL CLINIC.

We have received your appointment request.

Appointment Details:

Name: {appointment.full_name}
Date: {appointment_date}
Time: {appointment_time}
Status: Pending

Our clinic will review your request and contact you
regarding confirmation.

Thank you.

OJIBU DENTAL CLINIC
"""

    elif notification_type == 'approved':

        subject = 'Your Appointment Has Been Approved'

        message = f"""
Dear {appointment.full_name},

Your appointment request has been approved.

Appointment Details:

Name: {appointment.full_name}
Date: {appointment_date}
Time: {appointment_time}
Status: Approved

Thank you for choosing OJIBU DENTAL CLINIC.

Please contact the clinic if you need further assistance.
"""

    elif notification_type == 'cancelled':

        subject = 'Appointment Cancellation Notification'

        message = f"""
Dear {appointment.full_name},

Your appointment request has been cancelled.

Appointment Details:

Date: {appointment_date}
Time: {appointment_time}

Please contact OJIBU DENTAL CLINIC if you would
like to request another appointment.

Thank you.
"""

    else:
        return False

    try:
        return send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[appointment.email],
            fail_silently=False,
        )

    except Exception:
        import logging

        logger = logging.getLogger(__name__)

        logger.exception(
            'Unable to send appointment notification.'
        )

        return False
