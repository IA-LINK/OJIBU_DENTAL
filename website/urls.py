
from django.urls import path
from . import views
from .views import update_appointment_status, delete_medical_history

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),


    path('appointment/', views.appointment, name='appointment'),
    path('appointment/success/', views.appointment_success, name='appointment_success'),
    path('staff/appointments/', views.appointment_dashboard, name='appointment_dashboard'),
    path('staff/appointments/<int:appointment_id>/update/', update_appointment_status, name='update_appointment_status'),
path(
    "staff/reminders/",
    views.reminder_dashboard,
    name="reminder_dashboard"
),
path(
    "staff/patients/",
    views.patient_list,
    name="patient_list"
),
path(
    "staff/patients/export/csv/",
    views.export_patients_csv,
    name="export_patients_csv"
),
path(
    "staff/patients/export/pdf/",
    views.export_patients_pdf,
    name="export_patients_pdf"
),

path(
    "staff/patients/<str:email>/",
    views.patient_detail,
    name="patient_detail"
),

path(
    "staff/patients/register/",
    views.register_patient,
    name="register_patient"
),

path(
    "staff/patients/epr/<uuid:patient_id>/",
    views.patient_epr_detail,
    name="patient_epr_detail"
),
path(
    'patients/register/', views.register_patient, name='register_patient'),

path(
    'patients/<uuid:patient_id>/edit/',
    views.edit_patient,
    name='edit_patient'
),

path(
    'patients/<uuid:patient_id>/medical-history/add/',
    views.add_medical_history,
    name='add_medical_history'
),

path(
    'staff/patients/<uuid:patient_id>/medical-history/<int:history_id>/edit/',
    views.edit_medical_history,
    name='edit_medical_history'
),
path(
    'staff/patients/<uuid:patient_id>/medical-history/<int:history_id>/delete/',
    delete_medical_history,
    name='delete_medical_history'
),
path(
    "patients/<str:patient_id>/medical-history/<int:history_id>/delete/",
    views.delete_medical_history,
    name="delete_medical_history",
),

path(
    "staff/audit-logs/",
    views.audit_log_dashboard,
    name="audit_log_dashboard",
),
path(
    "staff/audit-logs/export/",
    views.export_audit_logs_csv,
    name="export_audit_logs_csv"
),
]
