
import csv
import calendar

from datetime import date, timedelta
from io import BytesIO

from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Count
from django.utils.dateparse import parse_date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .models import (
    Appointment,
    Patient,
    MedicalHistory,
    AuditLog,
)

from .forms import (
    AppointmentForm,
    PatientRegistrationForm,
    PatientProfileForm,
    MedicalHistoryForm,
)

from .notifications import send_appointment_notification

from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.utils import timezone

from website.models import Appointment

# ==========================================
# PUBLIC WEBSITE VIEWS
# ==========================================

def home(request):
    """Display the OJIBU DENTAL CLINIC homepage."""
    return render(request, 'website/home.html')


def about(request):
    """Display the dentist's professional profile."""
    return render(request, 'website/about.html')


# ==========================================
# PATIENT APPOINTMENT VIEWS
# ==========================================

def appointment(request):

    if request.method == "POST":
        form = AppointmentForm(request.POST)

        if form.is_valid():
            appointment = form.save(commit=False)

            # Find an existing patient using their email
            patient = Patient.objects.filter(
                email__iexact=appointment.email
            ).first()

            # Link appointment to registered patient
            if patient:
                appointment.patient = patient

            appointment.save()

            # Send appointment notification
            send_appointment_notification(appointment,"new")

            return redirect("appointment_success")

    else:
        form = AppointmentForm()

    return render(
        request,
        "website/appointment.html",
        {"form": form}
    )


def appointment_success(request):
    """Display appointment submission confirmation."""
    return render(
        request,
        'website/appointment_success.html'
    )


# ==========================================
# STAFF APPOINTMENT DASHBOARD
# ==========================================

@staff_member_required
def appointment_dashboard(request):
    """Display staff appointment dashboard."""

    today = timezone.localdate()

    # Calculate current week
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    # Search appointments
    search_query = request.GET.get('search', '').strip()

    appointments = Appointment.objects.all().order_by(
        '-appointment_date',
        '-appointment_time'
    )

    if search_query:
        appointments = appointments.filter(
            Q(full_name__icontains=search_query) |
            Q(phone_number__icontains=search_query)
        )

    # Filter appointments by status
    status_filter = request.GET.get('status', '')

    allowed_filters = [
        'Pending',
        'Approved',
        'Cancelled',
        'Completed'
    ]

    if status_filter in allowed_filters:
        appointments = appointments.filter(
            status=status_filter
        )

    # Pagination: 10 appointments per page
    paginator = Paginator(appointments, 10)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Today's appointments
    daily_appointments = Appointment.objects.filter(
        appointment_date=today
    ).order_by('appointment_time')

    # This week's appointments
    weekly_appointments = Appointment.objects.filter(
        appointment_date__range=[
            start_of_week,
            end_of_week
        ]
    ).order_by(
        'appointment_date',
        'appointment_time'
    )

    # Dashboard statistics
    context = {
        'today': today,
        'start_of_week': start_of_week,
        'end_of_week': end_of_week,

        'daily_appointments': daily_appointments,
        'weekly_appointments': weekly_appointments,

        'total_appointments': Appointment.objects.count(),

        'pending_appointments': Appointment.objects.filter(
            status='Pending'
        ).count(),

        'approved_appointments': Appointment.objects.filter(
            status='Approved'
        ).count(),

        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }

    return render(
        request,
        'website/appointment_dashboard.html',
        context
    )


# ==========================================
# APPOINTMENT STATUS MANAGEMENT
# ==========================================


@staff_member_required
@require_POST
def update_appointment_status(request, appointment_id):
    """Allow staff to update appointment status."""

    appointment_record = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    new_status = request.POST.get('status')

    allowed_statuses = [
        'Approved',
        'Cancelled',
        'Completed'
    ]

    if new_status not in allowed_statuses:
        messages.error(
            request,
            'Invalid appointment status.'
        )
        return redirect('appointment_dashboard')

    # Update appointment status.
    appointment_record.status = new_status
    appointment_record.save(update_fields=['status'])

    # Send email notification for approval or cancellation.
    if new_status in ['Approved', 'Cancelled']:
        try:
            send_appointment_notification(
                appointment_record,
                new_status
            )

            messages.success(
                request,
                f'Appointment successfully {new_status.lower()}. '
                'Email notification sent.'
            )

        except Exception:
            messages.warning(
                request,
                f'Appointment {new_status.lower()}, '
                'but email notification failed.'
            )

    else:
        messages.success(
            request,
            'Appointment successfully marked as completed.'
        )

    # Return to the patient's EPR when the appointment is linked.
    if appointment_record.patient:
        return redirect(
            'patient_epr_detail',
            patient_id=appointment_record.patient.patient_id
        )

    return redirect('appointment_dashboard')

@staff_member_required
def appointment_calendar(request):
    today = timezone.localdate()

    selected_date = request.GET.get(
        'date',
        today.isoformat()
    )

    try:
        selected_date = date.fromisoformat(selected_date)
    except ValueError:
        selected_date = today

    view_type = request.GET.get('view', 'month')

    appointments = Appointment.objects.all().order_by(
        'appointment_date',
        'appointment_time'
    )

    if view_type == 'day':
        appointments = appointments.filter(
            appointment_date=selected_date
        )

    elif view_type == 'week':
        start_date = selected_date - timedelta(
            days=selected_date.weekday()
        )
        end_date = start_date + timedelta(days=6)

        appointments = appointments.filter(
            appointment_date__range=(start_date, end_date)
        )

    else:
        view_type = 'month'

        start_date = selected_date.replace(day=1)
        last_day = calendar.monthrange(
            selected_date.year,
            selected_date.month
        )[1]

        end_date = selected_date.replace(day=last_day)

        appointments = appointments.filter(
            appointment_date__range=(start_date, end_date)
        )

    context = {
        'appointments': appointments,
        'selected_date': selected_date,
        'view_type': view_type,
        'today': today,
    }

    return render(
        request,
        'website/appointment_calendar.html',
        context
    )


@staff_member_required
def reminder_dashboard(request):
    today = timezone.localdate()

    reminders = Appointment.objects.filter(
        appointment_date__gte=today
    ).order_by("appointment_date", "appointment_time")

    context = {
        "reminders": reminders,
        "total_reminders": reminders.count(),
        "sent_reminders": reminders.filter(
            reminder_sent=True
        ).count(),
        "pending_reminders": reminders.filter(
            reminder_sent=False
        ).count(),
    }

    return render(
        request,
        "website/reminder_dashboard.html",
        context
    )


@staff_member_required
def patient_list(request):

    search_query = request.GET.get("search", "").strip()
    start_date_value = request.GET.get("start_date", "").strip()
    end_date_value = request.GET.get("end_date", "").strip()

    patients = Patient.objects.annotate(
        appointment_count=Count("appointments")
    )

    # Search by patient name, email or phone.
    if search_query:
        patients = patients.filter(
            Q(full_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    # Filter by registration date.
    start_date = parse_date(start_date_value)
    end_date = parse_date(end_date_value)

    if start_date:
        patients = patients.filter(
            created_at__date__gte=start_date
        )

    if end_date:
        patients = patients.filter(
            created_at__date__lte=end_date
        )

    patients = patients.order_by("full_name")

    context = {
        "patients": patients,
        "search_query": search_query,
        "start_date": start_date_value,
        "end_date": end_date_value,
        "total_patients": patients.count(),
    }

    return render(
        request,
        "website/patient_list.html",
        context
    )

@staff_member_required
def patient_detail(request, email):
    patient = get_object_or_404(
        Patient,
        email=email
    )

    return redirect(
        "patient_epr_detail",
        patient_id=patient.patient_id
    )


@staff_member_required
def register_patient(request):

    if request.method == "POST":
        form = PatientRegistrationForm(request.POST)

        if form.is_valid():
            patient = form.save()

            # Record patient registration activity.
            AuditLog.objects.create(
                staff_user=request.user,
                action="CREATE",
                record_type="Patient",
                record_id=str(patient.patient_id),
                description=(
                    f"Registered a new patient: "
                    f"{patient.full_name}"
                )
            )

            messages.success(
                request,
                "Patient registered successfully."
            )

            return redirect(
                "patient_epr_detail",
                patient_id=patient.patient_id
            )

    else:
        form = PatientRegistrationForm()

    return render(
        request,
        "website/register_patient.html",
        {"form": form}
    )

@staff_member_required
def patient_epr_detail(request, patient_id):
    patient = get_object_or_404(
        Patient,
        patient_id=patient_id
    )

    appointments = patient.appointments.all().order_by(
        "-appointment_date",
        "-appointment_time"
    )

    medical_histories = patient.medical_histories.all().order_by(
        "-created_at"
    )

    context = {
        "patient": patient,
        "appointments": appointments,
        "medical_histories": medical_histories,
    }

    return render(
        request,
        "website/patient_epr_detail.html",
        context
    )


@staff_member_required
def edit_patient(request, patient_id):

    patient = get_object_or_404(
        Patient,
        patient_id=patient_id
    )

    if request.method == "POST":
        form = PatientProfileForm(
            request.POST,
            instance=patient
        )

        if form.is_valid():

            form.save()

            # Record patient profile update.
            AuditLog.objects.create(
                staff_user=request.user,
                action="UPDATE",
                record_type="Patient",
                record_id=str(patient.patient_id),
                description=(
                    f"Updated the profile of patient: "
                    f"{patient.full_name}"
                )
            )

            messages.success(
                request,
                "Patient profile updated successfully."
            )

            return redirect(
                "patient_epr_detail",
                patient_id=patient.patient_id
            )

    else:
        form = PatientProfileForm(instance=patient)

    return render(
        request,
        "website/edit_patient.html",
        {
            "form": form,
            "patient": patient
        }
    )
@staff_member_required
def add_medical_history(request, patient_id):

    patient = get_object_or_404(
        Patient,
        patient_id=patient_id
    )

    if request.method == "POST":
        form = MedicalHistoryForm(request.POST)

        if form.is_valid():
            medical_history = form.save(commit=False)
            medical_history.patient = patient
            medical_history.save()

            # Record medical history creation.
            AuditLog.objects.create(
                staff_user=request.user,
                action="CREATE",
                record_type="Medical History",
                record_id=str(medical_history.id),
                description=(
                    f"Added medical history '{medical_history.title}' "
                    f"for patient {patient.full_name} "
                    f"(Patient ID: {patient.patient_id})"
                )
            )

            messages.success(
                request,
                "Medical history added successfully."
            )

            return redirect(
                "patient_epr_detail",
                patient_id=patient.patient_id
            )

    else:
        form = MedicalHistoryForm()

    return render(
        request,
        "website/add_medical_history.html",
        {
            "form": form,
            "patient": patient,
        }
    )
@staff_member_required
def edit_medical_history(request, patient_id, history_id):

    patient = get_object_or_404(
        Patient,
        patient_id=patient_id
    )

    medical_history = get_object_or_404(
        MedicalHistory,
        id=history_id,
        patient=patient
    )

    if request.method == "POST":
        form = MedicalHistoryForm(
            request.POST,
            instance=medical_history
        )

        if form.is_valid():
            form.save()

            # Record medical history update.
            AuditLog.objects.create(
                staff_user=request.user,
                action="UPDATE",
                record_type="Medical History",
                record_id=str(medical_history.id),
                description=(
                    f"Updated medical history "
                    f"'{medical_history.title}' "
                    f"for patient {patient.full_name} "
                    f"(Patient ID: {patient.patient_id})"
                )
            )

            messages.success(
                request,
                "Medical history updated successfully."
            )

            return redirect(
                "patient_epr_detail",
                patient_id=patient.patient_id
            )

    else:
        form = MedicalHistoryForm(instance=medical_history)

    return render(
        request,
        "website/edit_medical_history.html",
        {
            "form": form,
            "patient": patient,
            "medical_history": medical_history,
        }
    )



@staff_member_required
def delete_medical_history(request, patient_id, history_id):

    patient = get_object_or_404(
        Patient,
        patient_id=patient_id
    )

    medical_history = get_object_or_404(
        MedicalHistory,
        id=history_id,
        patient=patient
    )

    if request.method == "POST":

        history_title = medical_history.title
        history_record_id = str(medical_history.id)

        with transaction.atomic():

            AuditLog.objects.create(
                staff_user=request.user,
                action="DELETE",
                record_type="Medical History",
                record_id=history_record_id,
                description=(
                    f"Deleted medical history "
                    f"'{history_title}' "
                    f"for patient {patient.full_name} "
                    f"(Patient ID: {patient.patient_id})"
                )
            )

            medical_history.delete()

        messages.success(
            request,
            "Medical history deleted successfully."
        )

        return redirect(
            "patient_epr_detail",
            patient_id=patient.patient_id
        )

    return render(
        request,
        "website/delete_medical_history.html",
        {
            "patient": patient,
            "medical_history": medical_history,
        }
    )

@staff_member_required
def export_patients_csv(request):

    patients = Patient.objects.annotate(
        appointment_count=Count("appointments")
    ).order_by("full_name")

    response = HttpResponse(
        content_type="text/csv"
    )

    response["Content-Disposition"] = (
        'attachment; filename="ojibu_dental_patients.csv"'
    )

    writer = csv.writer(response)

    # CSV column headings.
    writer.writerow([
        "Patient ID",
        "Full Name",
        "Email",
        "Phone",
        "Date of Birth",
        "Address",
        "Registration Date",
        "Appointment Count",
    ])

    # Patient records.
    for patient in patients:
        writer.writerow([
            patient.patient_id,
            patient.full_name,
            patient.email,
            patient.phone,
            patient.date_of_birth or "",
            patient.address,
            patient.created_at.strftime("%Y-%m-%d"),
            patient.appointment_count,
        ])

    return response

@staff_member_required
def export_patients_pdf(request):

    patients = Patient.objects.annotate(
        appointment_count=Count("appointments")
    ).order_by("full_name")

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30,
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph(
            "OJIBU DENTAL CLINIC",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            "Patient Records Report",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 20))

    data = [[
        "Patient Name",
        "Email",
        "Phone",
        "Date of Birth",
        "Registered",
        "Appointments",
    ]]

    for patient in patients:
        data.append([
            patient.full_name,
            patient.email or "Not provided",
            patient.phone,
            str(patient.date_of_birth or "Not provided"),
            patient.created_at.strftime("%d %b %Y"),
            str(patient.appointment_count),
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[130, 150, 90, 90, 90, 85],
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#123b60")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("TOPPADDING", (0, 0), (-1, 0), 12),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f0f4f8")]),
    ]))

    elements.append(table)

    document.build(elements)

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="ojibu_dental_patients.pdf"'
    )

    response.write(pdf)

    return response


from django.core.exceptions import PermissionDenied


def audit_log_dashboard(request):

    # Only superusers or staff with audit viewing permission.
    if not (
        request.user.is_authenticated
        and (
            request.user.is_superuser
            or request.user.has_perm("website.view_auditlog")
        )
    ):
        raise PermissionDenied

    audit_logs = AuditLog.objects.select_related(
        "staff_user"
    ).all()

    # Search filters.
    search_query = request.GET.get("search", "").strip()
    action_filter = request.GET.get("action", "").strip()
    record_type_filter = request.GET.get(
        "record_type", ""
    ).strip()

    start_date_value = request.GET.get(
        "start_date", ""
    ).strip()

    end_date_value = request.GET.get(
        "end_date", ""
    ).strip()

    if search_query:
        audit_logs = audit_logs.filter(
            Q(staff_user__username__icontains=search_query) |
            Q(record_type__icontains=search_query) |
            Q(record_id__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Filter by action.
    allowed_actions = dict(AuditLog.ACTION_CHOICES)

    if action_filter in allowed_actions:
        audit_logs = audit_logs.filter(
            action=action_filter
        )
    else:
        action_filter = ""

    # Filter by record type.
    if record_type_filter:
        audit_logs = audit_logs.filter(
            record_type__iexact=record_type_filter
        )

    # Filter by date.
    start_date = parse_date(start_date_value)
    end_date = parse_date(end_date_value)

    if start_date:
        audit_logs = audit_logs.filter(
            created_at__date__gte=start_date
        )

    if end_date:
        audit_logs = audit_logs.filter(
            created_at__date__lte=end_date
        )

    # Paginate audit records.
    paginator = Paginator(audit_logs, 25)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "audit_logs": page_obj.object_list,
        "search_query": search_query,
        "action_filter": action_filter,
        "record_type_filter": record_type_filter,
        "start_date": start_date_value,
        "end_date": end_date_value,
        "total_logs": paginator.count,
        "action_choices": AuditLog.ACTION_CHOICES,
    }

    return render(
        request,
        "website/audit_log_dashboard.html",
        context
    )

@staff_member_required
def export_audit_logs_csv(request):

    # Only superusers or staff with audit-log viewing permission
    # can export audit records.
    if not (
        request.user.is_superuser
        or request.user.has_perm("website.view_auditlog")
    ):
        raise PermissionDenied

    audit_logs = AuditLog.objects.select_related(
        "staff_user"
    ).all().order_by("-created_at")

    response = HttpResponse(
        content_type="text/csv"
    )

    response["Content-Disposition"] = (
        'attachment; filename="clinic_audit_logs.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        "Staff User",
        "Action",
        "Record Type",
        "Record ID",
        "Description",
        "Date and Time",
    ])

    for log in audit_logs:
        writer.writerow([
            log.staff_user.username if log.staff_user else "Unknown",
            log.action,
            log.record_type,
            log.record_id,
            log.description,
            log.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        ])

    return response
    