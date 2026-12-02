
from django.contrib import admin, messages
from .models import Appointment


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

        updated = queryset.update(status='Approved')

        self.message_user(
            request,
            f'{updated} appointment(s) approved successfully.',
            messages.SUCCESS
        )

    @admin.action(description='Cancel selected appointments')
    def cancel_appointments(self, request, queryset):

        updated = queryset.update(status='Cancelled')

        self.message_user(
            request,
            f'{updated} appointment(s) cancelled.',
            messages.WARNING
        )

    @admin.action(description='Mark selected appointments as completed')
    def complete_appointments(self, request, queryset):

        updated = queryset.update(status='Completed')

        self.message_user(
            request,
            f'{updated} appointment(s) completed.',
            messages.SUCCESS
        )


admin.site.site_header = 'OJIBU DENTAL CLINIC ADMINISTRATION'

admin.site.site_title = 'OJIBU DENTAL ADMIN'

admin.site.index_title = 'Patient Appointment Management'
