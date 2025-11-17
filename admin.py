"""
Admin configuration for emergencies app.
"""
from django.contrib import admin
from .models import EmergencyCase, MedicalHistory


@admin.register(EmergencyCase)
class EmergencyCaseAdmin(admin.ModelAdmin):
    """Admin interface for EmergencyCase model."""
    list_display = [
        'id', 'patient', 'emergency_type', 'severity', 'status',
        'assigned_professional', 'created_at', 'location'
    ]
    list_filter = ['status', 'severity', 'emergency_type', 'created_at']
    search_fields = ['patient__username', 'description', 'location']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Emergency Information', {
            'fields': ('patient', 'emergency_type', 'description', 'severity', 'status')
        }),
        ('Location', {
            'fields': ('location', 'latitude', 'longitude')
        }),
        ('Assignment', {
            'fields': ('assigned_professional',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(MedicalHistory)
class MedicalHistoryAdmin(admin.ModelAdmin):
    """Admin interface for MedicalHistory model."""
    list_display = ['patient', 'blood_group', 'updated_at']
    list_filter = ['updated_at', 'blood_group']
    search_fields = ['patient__username', 'allergies', 'chronic_conditions']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Patient', {
            'fields': ('patient',)
        }),
        ('Medical Information', {
            'fields': ('blood_group', 'allergies', 'chronic_conditions', 'medications')
        }),
        ('Emergency Notes', {
            'fields': ('emergency_notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

