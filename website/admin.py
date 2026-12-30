
from django.contrib import admin, messages
from .notifications import send_appointment_notification
from .models import Appointment, Patient, AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        'staff_user',
        'action',
        'record_type',
        'record_id',
        'description',
        'created_at',
    )

    list_filter = (
        'action',
        'record_type',
        'created_at',
    )

    search_fields = (
        'staff_user__username',
        'record_type',
        'record_id',
        'description',
    )

    readonly_fields = (
        'staff_user',
        'action',
        'record_type',
        'record_id',
        'description',
        'created_at',
    )

    ordering = ('-created_at',)

    list_per_page = 30

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):

    list_display = (
        'full_name',
        'phone_number',
        'email',
        'appointment_date',
        'appointment_time',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'appointment_date',
    )

    search_fields = (
        'full_name',
        'phone_number',
        'email',
    )

    date_hierarchy = 'appointment_date'

    list_editable = ('status',)

    readonly_fields = ('created_at',)

    ordering = ('appointment_date', 'appointment_time')

    list_per_page = 20

    actions = [
        'approve_appointments',
        'cancel_appointments',
        'complete_appointments',
    ]


    @admin.action(description='Approve selected appointments')
    def approve_appointments(self, request, queryset):

        updated = 0

        for appointment in queryset:
            if appointment.status != 'Approved':

                appointment.status = 'Approved'

                appointment.save(
                    update_fields=['status']
                )

                send_appointment_notification(
                    appointment,
                    'approved'
                )

                updated += 1

        self.message_user(
            request,
            f'{updated} appointment(s) approved.',
            messages.SUCCESS
        )

    @admin.action(description='Cancel selected appointments')
    def cancel_appointments(self, request, queryset):

        updated = 0

        for appointment in queryset:
            if appointment.status != 'Cancelled':

                appointment.status = 'Cancelled'

                appointment.save(
                    update_fields=['status']
                )

                send_appointment_notification(
                    appointment,
                    'cancelled'
                )

                updated += 1

        self.message_user(
            request,
            f'{updated} appointment(s) cancelled.',
            messages.WARNING
        )

admin.site.site_header = 'OJIBU DENTAL CLINIC ADMINISTRATION'

admin.site.site_title = 'OJIBU DENTAL ADMIN'

admin.site.index_title = 'Patient Appointment Management'


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):

    list_display = (
        "patient_id",
        "full_name",
        "email",
        "phone",
        "created_at",
    )

    search_fields = (
        "full_name",
        "email",
        "phone",
    )

    readonly_fields = (
        "patient_id",
        "created_at",
        "updated_at",
    )

