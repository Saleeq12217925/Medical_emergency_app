"""
Emergency case and medical history models.
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class EmergencyCase(models.Model):
    """
    Model representing an emergency case reported by a patient.
    """
    EMERGENCY_TYPE_CHOICES = [
        ('cardiac', 'Cardiac'),
        ('trauma', 'Trauma'),
        ('respiratory', 'Respiratory'),
        ('neurological', 'Neurological'),
        ('other', 'Other'),
    ]
    
    SEVERITY_CHOICES = [
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]
    
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='emergency_cases',
        help_text='Patient who reported the emergency'
    )
    emergency_type = models.CharField(
        max_length=20,
        choices=EMERGENCY_TYPE_CHOICES,
        help_text='Type of emergency'
    )
    description = models.TextField(
        help_text='Detailed description of the emergency'
    )
    location = models.CharField(
        max_length=255,
        help_text='Address or location of the emergency'
    )
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Latitude coordinate (optional)'
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Longitude coordinate (optional)'
    )
    severity = models.CharField(
        max_length=10,
        choices=SEVERITY_CHOICES,
        default='medium',
        help_text='Severity level of the emergency'
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='pending',
        help_text='Current status of the emergency'
    )
    assigned_professional = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_emergencies',
        help_text='Medical professional assigned to this case'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Emergency Case'
        verbose_name_plural = 'Emergency Cases'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'severity']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.get_emergency_type_display()} - {self.patient.username} ({self.get_status_display()})"
    
    def get_severity_color(self):
        """Return Bootstrap color class based on severity."""
        colors = {
            'critical': 'danger',
            'high': 'warning',
            'medium': 'info',
            'low': 'success',
        }
        return colors.get(self.severity, 'secondary')
    
    def is_active(self):
        """Check if emergency is still active (not resolved)."""
        return self.status != 'resolved'


class MedicalHistory(models.Model):
    """
    Model storing medical history information for patients.
    """
    patient = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='medical_history',
        help_text='Patient this medical history belongs to'
    )
    blood_group = models.CharField(
        max_length=10,
        blank=True,
        help_text='Blood group (e.g., A+, B-, O+, AB+)'
    )
    allergies = models.TextField(
        blank=True,
        help_text='List of known allergies'
    )
    chronic_conditions = models.TextField(
        blank=True,
        help_text='Chronic medical conditions'
    )
    medications = models.TextField(
        blank=True,
        help_text='Current medications'
    )
    emergency_notes = models.TextField(
        blank=True,
        help_text='Additional emergency medical notes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Medical History'
        verbose_name_plural = 'Medical Histories'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Medical History - {self.patient.username}"

