"""
Views for emergency cases and medical history management.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from users.decorators import verified_professional_required
from .models import EmergencyCase, MedicalHistory
from .forms import EmergencyCaseForm, EmergencyStatusUpdateForm, MedicalHistoryForm


@login_required
def patient_dashboard(request):
    """
    Dashboard for patients showing their active emergencies.
    """
    if not request.user.is_patient():
        messages.error(request, 'Access denied. This page is for patients only.')
        return redirect('users:dashboard')
    
    active_emergencies = EmergencyCase.objects.filter(
        patient=request.user,
        status__in=['pending', 'assigned', 'in_progress']
    ).order_by('-created_at')
    
    resolved_emergencies = EmergencyCase.objects.filter(
        patient=request.user,
        status='resolved'
    ).order_by('-created_at')[:5]
    
    context = {
        'active_emergencies': active_emergencies,
        'resolved_emergencies': resolved_emergencies,
    }
    return render(request, 'emergencies/patient_dashboard.html', context)


@login_required
@verified_professional_required
def professional_dashboard(request):
    """
    Dashboard for verified medical professionals showing pending emergencies.
    """
    
    # Get filter parameters
    severity_filter = request.GET.get('severity', '')
    type_filter = request.GET.get('type', '')
    status_filter = request.GET.get('status', 'pending')
    search_query = request.GET.get('search', '')
    
    # Base queryset - all emergencies
    emergencies = EmergencyCase.objects.all().order_by('-created_at')
    
    # Apply filters
    if severity_filter:
        emergencies = emergencies.filter(severity=severity_filter)
    if type_filter:
        emergencies = emergencies.filter(emergency_type=type_filter)
    if status_filter:
        emergencies = emergencies.filter(status=status_filter)
    if search_query:
        emergencies = emergencies.filter(
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query) |
            Q(patient__username__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(emergencies, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get assigned emergencies
    assigned_emergencies = EmergencyCase.objects.filter(
        assigned_professional=request.user,
        status__in=['assigned', 'in_progress']
    ).order_by('-created_at')
    
    context = {
        'page_obj': page_obj,
        'assigned_emergencies': assigned_emergencies,
        'severity_filter': severity_filter,
        'type_filter': type_filter,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'emergencies/professional_dashboard.html', context)


@login_required
def create_emergency(request):
    """
    Allow patients to create a new emergency case.
    """
    if not request.user.is_patient():
        messages.error(request, 'Only patients can create emergency cases.')
        return redirect('users:dashboard')
    
    if request.method == 'POST':
        form = EmergencyCaseForm(request.POST)
        if form.is_valid():
            emergency = form.save(commit=False)
            emergency.patient = request.user
            emergency.save()
            messages.success(request, 'Emergency case created successfully! A medical professional will be assigned soon.')
            return redirect('emergencies:patient_dashboard')
    else:
        form = EmergencyCaseForm()
    
    return render(request, 'emergencies/create_emergency.html', {'form': form})


@login_required
def emergency_detail(request, pk):
    """
    Display detailed view of an emergency case.
    Shows medical history if user is a medical professional.
    """
    emergency = get_object_or_404(EmergencyCase, pk=pk)
    
    # Check access permissions
    can_view = (
        emergency.patient == request.user or
        request.user.can_access_professional_features() or
        request.user.is_staff
    )
    
    if not can_view:
        messages.error(request, 'You do not have permission to view this emergency case.')
        return redirect('users:dashboard')
    
    # Get medical history if user is verified professional
    medical_history = None
    if request.user.can_access_professional_features() and emergency.patient:
        try:
            medical_history = emergency.patient.medical_history
        except MedicalHistory.DoesNotExist:
            pass
    
    # Status update form for verified professionals
    status_form = None
    can_update_status = (
        request.user.can_access_professional_features() and
        (emergency.assigned_professional == request.user or request.user.is_staff)
    )
    
    if can_update_status and request.method == 'POST':
        status_form = EmergencyStatusUpdateForm(request.POST, instance=emergency)
        if status_form.is_valid():
            status_form.save()
            messages.success(request, 'Emergency status updated successfully!')
            return redirect('emergencies:emergency_detail', pk=pk)
    else:
        if can_update_status:
            status_form = EmergencyStatusUpdateForm(instance=emergency)
    
    context = {
        'emergency': emergency,
        'medical_history': medical_history,
        'status_form': status_form,
        'can_update_status': can_update_status,
    }
    return render(request, 'emergencies/emergency_detail.html', context)


@login_required
@verified_professional_required
def accept_emergency(request, pk):
    """
    Allow verified medical professionals to accept/assign themselves to an emergency.
    """
    
    emergency = get_object_or_404(EmergencyCase, pk=pk)
    
    if emergency.status == 'resolved':
        messages.warning(request, 'This emergency has already been resolved.')
        return redirect('emergencies:emergency_detail', pk=pk)
    
    if emergency.assigned_professional and emergency.assigned_professional != request.user:
        messages.warning(request, 'This emergency is already assigned to another professional.')
        return redirect('emergencies:emergency_detail', pk=pk)
    
    emergency.assigned_professional = request.user
    emergency.status = 'assigned'
    emergency.save()
    
    messages.success(request, f'You have been assigned to emergency case #{emergency.id}.')
    return redirect('emergencies:emergency_detail', pk=pk)


@login_required
def medical_history_view(request):
    """
    Display and edit medical history for patients.
    """
    if not request.user.is_patient():
        messages.error(request, 'Only patients can manage their medical history.')
        return redirect('users:dashboard')
    
    try:
        medical_history = request.user.medical_history
    except MedicalHistory.DoesNotExist:
        medical_history = None
    
    if request.method == 'POST':
        if medical_history:
            form = MedicalHistoryForm(request.POST, instance=medical_history)
        else:
            form = MedicalHistoryForm(request.POST)
        
        if form.is_valid():
            medical_history = form.save(commit=False)
            medical_history.patient = request.user
            medical_history.save()
            messages.success(request, 'Medical history updated successfully!')
            return redirect('emergencies:medical_history')
    else:
        if medical_history:
            form = MedicalHistoryForm(instance=medical_history)
        else:
            form = MedicalHistoryForm()
    
    return render(request, 'emergencies/medical_history.html', {
        'form': form,
        'medical_history': medical_history
    })

