"""
Forms for emergency cases and medical history.
"""
from django import forms
from .models import EmergencyCase, MedicalHistory


class EmergencyCaseForm(forms.ModelForm):
    """Form for creating/editing emergency cases."""
    class Meta:
        model = EmergencyCase
        fields = ['emergency_type', 'description', 'location', 'latitude', 'longitude', 'severity']
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Describe the emergency situation in detail...'
            }),
            'location': forms.TextInput(attrs={
                'placeholder': 'Enter address or location'
            }),
            'latitude': forms.NumberInput(attrs={
                'step': 'any',
                'placeholder': 'Optional'
            }),
            'longitude': forms.NumberInput(attrs={
                'step': 'any',
                'placeholder': 'Optional'
            }),
            'emergency_type': forms.Select(attrs={'class': 'form-select'}),
            'severity': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['description'].required = True
        self.fields['location'].required = True
        self.fields['latitude'].required = False
        self.fields['longitude'].required = False


class EmergencyStatusUpdateForm(forms.ModelForm):
    """Form for updating emergency status (for medical professionals)."""
    class Meta:
        model = EmergencyCase
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'})
        }


class MedicalHistoryForm(forms.ModelForm):
    """Form for creating/editing medical history."""
    class Meta:
        model = MedicalHistory
        fields = ['blood_group', 'allergies', 'chronic_conditions', 'medications', 'emergency_notes']
        widgets = {
            'blood_group': forms.TextInput(attrs={
                'placeholder': 'e.g., A+, B-, O+, AB+'
            }),
            'allergies': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'List any known allergies...'
            }),
            'chronic_conditions': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'List any chronic medical conditions...'
            }),
            'medications': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'List current medications...'
            }),
            'emergency_notes': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Any additional emergency medical notes...'
            }),
        }

