"""
URL configuration for emergencies app.
"""
from django.urls import path
from . import views

app_name = 'emergencies'

urlpatterns = [
    path('patient-dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('professional-dashboard/', views.professional_dashboard, name='professional_dashboard'),
    path('create/', views.create_emergency, name='create_emergency'),
    path('<int:pk>/', views.emergency_detail, name='emergency_detail'),
    path('<int:pk>/accept/', views.accept_emergency, name='accept_emergency'),
    path('medical-history/', views.medical_history_view, name='medical_history'),
]

