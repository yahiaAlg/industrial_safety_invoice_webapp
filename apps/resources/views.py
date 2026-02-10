"""
Views for resource management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import datetime, timedelta

from .models import Trainer, Engineer, Equipment, EquipmentMaintenance, ResourceAllocation
from .forms import (
    TrainerForm, EngineerForm, EquipmentForm, EquipmentMaintenanceForm,
    ResourceAllocationForm, ResourceSearchForm
)

@login_required
def resource_dashboard_view(request):
    """Resource management dashboard"""
    # Resource counts
    total_trainers = Trainer.objects.filter(is_active=True).count()
    total_engineers = Engineer.objects.filter(is_active=True).count()
    total_equipment = Equipment.objects.filter(is_active=True).count()
    
    # Availability metrics
    available_trainers = Trainer.objects.filter(
        is_active=True
    ).count()  # Simplified - could check actual availability
    
    available_engineers = Engineer.objects.filter(
        is_active=True
    ).count()  # Simplified - could check workload
    
    available_equipment = Equipment.objects.filter(
        status='disponible',
        is_active=True
    ).count()
    
    # Maintenance alerts
    equipment_needing_maintenance = Equipment.objects.filter(
        next_maintenance_date__lte=timezone.now().date() + timedelta(days=7),
        is_active=True
    )
    
    # Recent allocations
    recent_allocations = ResourceAllocation.objects.select_related(
        'trainer', 'engineer', 'equipment'
    ).order_by('-created_at')[:5]
    
    # Overloaded resources
    overloaded_engineers = Engineer.objects.filter(
        is_active=True
    ).annotate(
        active_projects=Count('projectteam', filter=Q(
            projectteam__is_active=True,
            projectteam__project__status='en_cours'
        ))
    ).filter(active_projects__gt=models.F('max_projects'))
    
    context = {
        'total_trainers': total_trainers,
        'total_engineers': total_engineers,
        'total_equipment': total_equipment,
        'available_trainers': available_trainers,
        'available_engineers': available_engineers,
        'available_equipment': available_equipment,
        'equipment_needing_maintenance': equipment_needing_maintenance,
        'recent_allocations': recent_allocations,
        'overloaded_engineers': overloaded_engineers,
    }
    
    return render(request, 'resources/dashboard.html', context)

# Trainer Views

@login_required
def trainer_list_view(request):
    """List all trainers with search and filtering"""
    form = ResourceSearchForm(request.GET)
    trainers = Trainer.objects.select_related('user').all()
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        is_active = form.cleaned_data.get('is_active')
        is_external = form.cleaned_data.get('is_external')
        
        if search:
            trainers = trainers.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(specializations__icontains=search) |
                Q(employee_id__icontains=search)
            )
        
        if is_active == 'true':
            trainers = trainers.filter(is_active=True)
        elif is_active == 'false':
            trainers = trainers.filter(is_active=False)
        
        if is_external == 'true':
            trainers = trainers.filter(is_external=True)
        elif is_external == 'false':
            trainers = trainers.filter(is_external=False)
    
    # Annotate with session counts
    trainers = trainers.annotate(
        total_sessions=Count('session'),
        current_month_sessions=Count('session', filter=Q(
            session__start_date__gte=timezone.now().date().replace(day=1)
        ))
    ).order_by('user__last_name')
    
    paginator = Paginator(trainers, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
    }
    return render(request, 'resources/trainer_list.html', context)

@login_required
def trainer_create_view(request):
    """Create new trainer"""
    if request.method == 'POST':
        form = TrainerForm(request.POST, request.FILES)
        if form.is_valid():
            # Create user first
            user = User.objects.create_user(
                username=form.cleaned_data['employee_id'],
                email=form.cleaned_data['email'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            
            # Create trainer profile
            trainer = form.save(commit=False)
            trainer.user = user
            trainer.save()
            
            messages.success(request, f'Formateur {trainer.full_name} créé avec succès!')
            return redirect('resources:trainer_detail', trainer_id=trainer.id)
    else:
        form = TrainerForm()
    
    return render(request, 'resources/trainer_form.html', {
        'form': form,
        'title': 'Nouveau Formateur'
    })

@login_required
def trainer_detail_view(request, trainer_id):
    """View trainer details"""
    trainer = get_object_or_404(Trainer, id=trainer_id)
    
    # Get recent sessions
    recent_sessions = trainer.session_set.select_related('formation').order_by('-start_date')[:10]
    
    # Get upcoming sessions
    upcoming_sessions = trainer.session_set.filter(
        start_date__gte=timezone.now().date(),
        status__in=['planifiee', 'confirmee']
    ).order_by('start_date')[:5]
    
    context = {
        'trainer': trainer,
        'recent_sessions': recent_sessions,
        'upcoming_sessions': upcoming_sessions,
    }
    return render(request, 'resources/trainer_detail.html', context)

@login_required
def trainer_edit_view(request, trainer_id):
    """Edit trainer"""
    trainer = get_object_or_404(Trainer, id=trainer_id)
    
    if request.method == 'POST':
        form = TrainerForm(request.POST, request.FILES, instance=trainer)
        if form.is_valid():
            # Update user info
            user = trainer.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()
            
            # Update trainer
            form.save()
            messages.success(request, 'Formateur mis à jour avec succès!')
            return redirect('resources:trainer_detail', trainer_id=trainer.id)
    else:
        form = TrainerForm(instance=trainer)
    
    return render(request, 'resources/trainer_form.html', {
        'form': form,
        'trainer': trainer,
        'title': f'Modifier {trainer.full_name}'
    })

@login_required
@require_http_methods(["POST"])
def trainer_toggle_active_view(request, trainer_id):
    """Toggle trainer active status"""
    trainer = get_object_or_404(Trainer, id=trainer_id)
    
    # Check for active sessions
    if trainer.is_active:
        active_sessions = trainer.session_set.filter(
            status__in=['planifiee', 'confirmee', 'en_cours']
        ).count()
        
        if active_sessions > 0:
            return JsonResponse({
                'success': False,
                'error': f'Impossible de désactiver: {active_sessions} session(s) active(s).'
            })
    
    trainer.is_active = not trainer.is_active
    trainer.save()
    
    status = "activé" if trainer.is_active else "désactivé"
    messages.success(request, f'Formateur {trainer.full_name} {status}.')
    
    return JsonResponse({'success': True, 'is_active': trainer.is_active})

@login_required
def trainer_schedule_view(request, trainer_id):
    """View trainer schedule"""
    trainer = get_object_or_404(Trainer, id=trainer_id)
    
    # Get sessions for calendar view
    sessions = trainer.session_set.filter(
        start_date__gte=timezone.now().date() - timedelta(days=30),
        start_date__lte=timezone.now().date() + timedelta(days=90)
    ).select_related('formation').order_by('start_date')
    
    context = {
        'trainer': trainer,
        'sessions': sessions,
    }
    return render(request, 'resources/trainer_schedule.html', context)

# Engineer Views

@login_required
def engineer_list_view(request):
    """List all engineers with search and filtering"""
    form = ResourceSearchForm(request.GET)
    engineers = Engineer.objects.select_related('user').all()
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        is_active = form.cleaned_data.get('is_active')
        is_external = form.cleaned_data.get('is_external')
        
        if search:
            engineers = engineers.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(specializations__icontains=search) |
                Q(employee_id__icontains=search)
            )
        
        if is_active == 'true':
            engineers = engineers.filter(is_active=True)
        elif is_active == 'false':
            engineers = engineers.filter(is_active=False)
        
        if is_external == 'true':
            engineers = engineers.filter(is_external=True)
        elif is_external == 'false':
            engineers = engineers.filter(is_external=False)
    
    # Annotate with project counts
    engineers = engineers.annotate(
        total_projects=Count('projectteam'),
        active_projects=Count('projectteam', filter=Q(
            projectteam__is_active=True,
            projectteam__project__status='en_cours'
        ))
    ).order_by('user__last_name')
    
    paginator = Paginator(engineers, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
    }
    return render(request, 'resources/engineer_list.html', context)

@login_required
def engineer_create_view(request):
    """Create new engineer"""
    if request.method == 'POST':
        form = EngineerForm(request.POST, request.FILES)
        if form.is_valid():
            # Create user first
            user = User.objects.create_user(
                username=form.cleaned_data['employee_id'],
                email=form.cleaned_data['email'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            
            # Create engineer profile
            engineer = form.save(commit=False)
            engineer.user = user
            engineer.save()
            
            messages.success(request, f'Ingénieur {engineer.full_name} créé avec succès!')
            return redirect('resources:engineer_detail', engineer_id=engineer.id)
    else:
        form = EngineerForm()
    
    return render(request, 'resources/engineer_form.html', {
        'form': form,
        'title': 'Nouvel Ingénieur'
    })

@login_required
def engineer_detail_view(request, engineer_id):
    """View engineer details"""
    engineer = get_object_or_404(Engineer, id=engineer_id)
    
    # Get active projects
    from apps.etudes.models import ProjectTeam
    active_projects = ProjectTeam.objects.filter(
        engineer=engineer,
        is_active=True
    ).select_related('project')[:10]
    
    # Get completed projects
    completed_projects = ProjectTeam.objects.filter(
        engineer=engineer,
        project__status='termine'
    ).select_related('project').order_by('-project__actual_end_date')[:5]
    
    context = {
        'engineer': engineer,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
    }
    return render(request, 'resources/engineer_detail.html', context)

@login_required
def engineer_edit_view(request, engineer_id):
    """Edit engineer"""
    engineer = get_object_or_404(Engineer, id=engineer_id)
    
    if request.method == 'POST':
        form = EngineerForm(request.POST, request.FILES, instance=engineer)
        if form.is_valid():
            # Update user info
            user = engineer.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()
            
            # Update engineer
            form.save()
            messages.success(request, 'Ingénieur mis à jour avec succès!')
            return redirect('resources:engineer_detail', engineer_id=engineer.id)
    else:
        form = EngineerForm(instance=engineer)
    
    return render(request, 'resources/engineer_form.html', {
        'form': form,
        'engineer': engineer,
        'title': f'Modifier {engineer.full_name}'
    })

@login_required
@require_http_methods(["POST"])
def engineer_toggle_active_view(request, engineer_id):
    """Toggle engineer active status"""
    engineer = get_object_or_404(Engineer, id=engineer_id)
    
    # Check for active projects
    if engineer.is_active:
        active_projects = engineer.active_projects_count
        
        if active_projects > 0:
            return JsonResponse({
                'success': False,
                'error': f'Impossible de désactiver: {active_projects} projet(s) actif(s).'
            })
    
    engineer.is_active = not engineer.is_active
    engineer.save()
    
    status = "activé" if engineer.is_active else "désactivé"
    messages.success(request, f'Ingénieur {engineer.full_name} {status}.')
    
    return JsonResponse({'success': True, 'is_active': engineer.is_active})

@login_required
def engineer_workload_view(request, engineer_id):
    """View engineer workload"""
    engineer = get_object_or_404(Engineer, id=engineer_id)
    
    # Get project assignments
    from apps.etudes.models import ProjectTeam
    assignments = ProjectTeam.objects.filter(
        engineer=engineer,
        is_active=True
    ).select_related('project').order_by('start_date')
    
    context = {
        'engineer': engineer,
        'assignments': assignments,
    }
    return render(request, 'resources/engineer_workload.html', context)

# Equipment Views

@login_required
def equipment_list_view(request):
    """List all equipment with search and filtering"""
    equipment_type_filter = request.GET.get('type', '')
    status_filter = request.GET.get('status', '')
    search_query = request.GET.get('search', '')
    
    equipment = Equipment.objects.all()
    
    if equipment_type_filter:
        equipment = equipment.filter(equipment_type=equipment_type_filter)
    
    if status_filter:
        equipment = equipment.filter(status=status_filter)
    
    if search_query:
        equipment = equipment.filter(
            Q(name__icontains=search_query) |
            Q(serial_number__icontains=search_query) |
            Q(model__icontains=search_query) |
            Q(manufacturer__icontains=search_query)
        )
    
    equipment = equipment.order_by('name')
    
    paginator = Paginator(equipment, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'equipment_type_filter': equipment_type_filter,
        'status_filter': status_filter,
        'search_query': search_query,
        'equipment_types': Equipment._meta.get_field('equipment_type').choices,
        'status_choices': Equipment._meta.get_field('status').choices,
    }
    return render(request, 'resources/equipment_list.html', context)

@login_required
def equipment_create_view(request):
    """Create new equipment"""
    if request.method == 'POST':
        form = EquipmentForm(request.POST)
        if form.is_valid():
            equipment = form.save()
            messages.success(request, f'Équipement {equipment.name} créé avec succès!')
            return redirect('resources:equipment_detail', equipment_id=equipment.id)
    else:
        form = EquipmentForm()
    
    return render(request, 'resources/equipment_form.html', {
        'form': form,
        'title': 'Nouvel Équipement'
    })

@login_required
def equipment_detail_view(request, equipment_id):
    """View equipment details"""
    equipment = get_object_or_404(Equipment, id=equipment_id)
    
    # Get maintenance history
    maintenance_history = equipment.maintenance_history.order_by('-maintenance_date')[:10]
    
    context = {
        'equipment': equipment,
        'maintenance_history': maintenance_history,
    }
    return render(request, 'resources/equipment_detail.html', context)

@login_required
def equipment_edit_view(request, equipment_id):
    """Edit equipment"""
    equipment = get_object_or_404(Equipment, id=equipment_id)
    
    if request.method == 'POST':
        form = EquipmentForm(request.POST, instance=equipment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Équipement mis à jour avec succès!')
            return redirect('resources:equipment_detail', equipment_id=equipment.id)
    else:
        form = EquipmentForm(instance=equipment)
    
    return render(request, 'resources/equipment_form.html', {
        'form': form,
        'equipment': equipment,
        'title': f'Modifier {equipment.name}'
    })

@login_required
@require_http_methods(["POST"])
def equipment_toggle_active_view(request, equipment_id):
    """Toggle equipment active status"""
    equipment = get_object_or_404(Equipment, id=equipment_id)
    equipment.is_active = not equipment.is_active
    equipment.save()
    
    status = "activé" if equipment.is_active else "désactivé"
    messages.success(request, f'Équipement {equipment.name} {status}.')
    
    return JsonResponse({'success': True, 'is_active': equipment.is_active})

# Equipment Maintenance Views

@login_required
def equipment_maintenance_add_view(request, equipment_id):
    """Add maintenance record to equipment"""
    equipment = get_object_or_404(Equipment, id=equipment_id)
    
    if request.method == 'POST':
        form = EquipmentMaintenanceForm(request.POST, request.FILES)
        if form.is_valid():
            maintenance = form.save(commit=False)
            maintenance.equipment = equipment
            maintenance.save()
            messages.success(request, 'Maintenance enregistrée avec succès!')
            return redirect('resources:equipment_detail', equipment_id=equipment.id)
    else:
        form = EquipmentMaintenanceForm()
    
    return render(request, 'resources/equipment_maintenance_form.html', {
        'form': form,
        'equipment': equipment,
        'title': 'Nouvelle Maintenance'
    })

@login_required
def equipment_maintenance_detail_view(request, maintenance_id):
    """View maintenance details"""
    maintenance = get_object_or_404(EquipmentMaintenance, id=maintenance_id)
    
    context = {
        'maintenance': maintenance,
    }
    return render(request, 'resources/equipment_maintenance_detail.html', context)

@login_required
def equipment_maintenance_edit_view(request, maintenance_id):
    """Edit maintenance record"""
    maintenance = get_object_or_404(EquipmentMaintenance, id=maintenance_id)
    
    if request.method == 'POST':
        form = EquipmentMaintenanceForm(request.POST, request.FILES, instance=maintenance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Maintenance mise à jour avec succès!')
            return redirect('resources:equipment_maintenance_detail', maintenance_id=maintenance.id)
    else:
        form = EquipmentMaintenanceForm(instance=maintenance)
    
    return render(request, 'resources/equipment_maintenance_form.html', {
        'form': form,
        'maintenance': maintenance,
        'equipment': maintenance.equipment,
        'title': 'Modifier Maintenance'
    })

@login_required
@require_http_methods(["POST"])
def equipment_maintenance_delete_view(request, maintenance_id):
    """Delete maintenance record"""
    maintenance = get_object_or_404(EquipmentMaintenance, id=maintenance_id)
    equipment_id = maintenance.equipment.id
    
    maintenance.delete()
    messages.success(request, 'Maintenance supprimée avec succès!')
    return redirect('resources:equipment_detail', equipment_id=equipment_id)

@login_required
def maintenance_list_view(request):
    """List all maintenance records"""
    maintenance_records = EquipmentMaintenance.objects.select_related('equipment').order_by('-maintenance_date')
    
    paginator = Paginator(maintenance_records, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'resources/maintenance_list.html', context)

# Resource Allocation Views

@login_required
def resource_allocation_list_view(request):
    """List all resource allocations"""
    allocations = ResourceAllocation.objects.select_related(
        'trainer', 'engineer', 'equipment', 'formation_session', 'etude_project'
    ).order_by('-start_date')
    
    paginator = Paginator(allocations, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'resources/resource_allocation_list.html', context)

@login_required
def resource_allocation_create_view(request):
    """Create new resource allocation"""
    if request.method == 'POST':
        form = ResourceAllocationForm(request.POST)
        if form.is_valid():
            allocation = form.save()
            messages.success(request, 'Allocation de ressource créée avec succès!')
            return redirect('resources:resource_allocation_detail', allocation_id=allocation.id)
    else:
        form = ResourceAllocationForm()
    
    return render(request, 'resources/resource_allocation_form.html', {
        'form': form,
        'title': 'Nouvelle Allocation'
    })

@login_required
def resource_allocation_detail_view(request, allocation_id):
    """View resource allocation details"""
    allocation = get_object_or_404(ResourceAllocation, id=allocation_id)
    
    context = {
        'allocation': allocation,
    }
    return render(request, 'resources/resource_allocation_detail.html', context)

@login_required
def resource_allocation_edit_view(request, allocation_id):
    """Edit resource allocation"""
    allocation = get_object_or_404(ResourceAllocation, id=allocation_id)
    
    if request.method == 'POST':
        form = ResourceAllocationForm(request.POST, instance=allocation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Allocation mise à jour avec succès!')
            return redirect('resources:resource_allocation_detail', allocation_id=allocation.id)
    else:
        form = ResourceAllocationForm(instance=allocation)
    
    return render(request, 'resources/resource_allocation_form.html', {
        'form': form,
        'allocation': allocation,
        'title': 'Modifier Allocation'
    })

@login_required
@require_http_methods(["POST"])
def resource_allocation_delete_view(request, allocation_id):
    """Delete resource allocation"""
    allocation = get_object_or_404(ResourceAllocation, id=allocation_id)
    allocation.delete()
    messages.success(request, 'Allocation supprimée avec succès!')
    return redirect('resources:resource_allocation_list')

# AJAX API Views

@login_required
def trainer_availability_api(request):
    """Check trainer availability"""
    trainer_id = request.GET.get('trainer_id')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if not all([trainer_id, start_date, end_date]):
        return JsonResponse({'error': 'Paramètres manquants'})
    
    try:
        trainer = Trainer.objects.get(id=trainer_id)
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    except (Trainer.DoesNotExist, ValueError):
        return JsonResponse({'error': 'Paramètres invalides'})
    
    # Check for conflicting sessions
    from apps.formations.models import Session
    conflicts = Session.objects.filter(
        trainer=trainer,
        start_date__lte=end_date,
        end_date__gte=start_date,
        status__in=['confirmee', 'en_cours']
    )
    
    return JsonResponse({
        'available': not conflicts.exists(),
        'conflicts': [str(session) for session in conflicts]
    })

@login_required
def engineer_availability_api(request):
    """Check engineer availability"""
    engineer_id = request.GET.get('engineer_id')
    
    if not engineer_id:
        return JsonResponse({'error': 'ID ingénieur manquant'})
    
    try:
        engineer = Engineer.objects.get(id=engineer_id)
    except Engineer.DoesNotExist:
        return JsonResponse({'error': 'Ingénieur non trouvé'})
    
    return JsonResponse({
        'workload_percentage': engineer.workload_percentage,
        'active_projects': engineer.active_projects_count,
        'max_projects': engineer.max_projects,
        'is_overloaded': engineer.is_overloaded
    })

@login_required
def equipment_availability_api(request):
    """Check equipment availability"""
    equipment_id = request.GET.get('equipment_id')
    
    if not equipment_id:
        return JsonResponse({'error': 'ID équipement manquant'})
    
    try:
        equipment = Equipment.objects.get(id=equipment_id)
    except Equipment.DoesNotExist:
        return JsonResponse({'error': 'Équipement non trouvé'})
    
    return JsonResponse({
        'available': equipment.is_available,
        'status': equipment.get_status_display(),
        'needs_maintenance': equipment.needs_maintenance,
        'next_maintenance_date': equipment.next_maintenance_date.isoformat() if equipment.next_maintenance_date else None
    })

@login_required
def resource_search_api(request):
    """AJAX endpoint for resource search"""
    query = request.GET.get('q', '').strip()
    resource_type = request.GET.get('type', '')
    
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    results = []
    
    if resource_type in ['', 'trainer']:
        trainers = Trainer.objects.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(specializations__icontains=query),
            is_active=True
        )[:5]
        
        for trainer in trainers:
            results.append({
                'id': trainer.id,
                'type': 'trainer',
                'text': str(trainer),
                'specializations': trainer.specializations
            })
    
    if resource_type in ['', 'engineer']:
        engineers = Engineer.objects.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(specializations__icontains=query),
            is_active=True
        )[:5]
        
        for engineer in engineers:
            results.append({
                'id': engineer.id,
                'type': 'engineer',
                'text': str(engineer),
                'specializations': engineer.specializations
            })
    
    if resource_type in ['', 'equipment']:
        equipment = Equipment.objects.filter(
            Q(name__icontains=query) |
            Q(model__icontains=query) |
            Q(manufacturer__icontains=query),
            is_active=True
        )[:5]
        
        for item in equipment:
            results.append({
                'id': item.id,
                'type': 'equipment',
                'text': str(item),
                'status': item.get_status_display()
            })
    
    return JsonResponse({'results': results[:15]})