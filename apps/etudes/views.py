"""
Views for études (industrial safety studies) management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import datetime, timedelta

from .models import StudyType, StudyProject, ProjectPhase, Deliverable, ProjectExpense, ProjectTeam, ProjectMilestone
from .forms import (
    StudyTypeForm, StudyProjectForm, ProjectPhaseForm, DeliverableForm,
    ProjectExpenseForm, ProjectTeamForm, ProjectMilestoneForm, ProjectSearchForm
)

# Study Type Views

@login_required
def study_type_list_view(request):
    """List all study types"""
    study_types = StudyType.objects.all().order_by('name')
    
    context = {
        'study_types': study_types,
    }
    return render(request, 'etudes/study_type_list.html', context)

@login_required
def study_type_create_view(request):
    """Create new study type"""
    if request.method == 'POST':
        form = StudyTypeForm(request.POST)
        if form.is_valid():
            study_type = form.save()
            messages.success(request, f'Type d\'étude {study_type.name} créé avec succès!')
            return redirect('etudes:study_type_detail', type_id=study_type.id)
    else:
        form = StudyTypeForm()
    
    return render(request, 'etudes/study_type_form.html', {
        'form': form,
        'title': 'Nouveau Type d\'Étude'
    })

@login_required
def study_type_detail_view(request, type_id):
    """View study type details"""
    study_type = get_object_or_404(StudyType, id=type_id)
    
    # Get related projects
    projects = StudyProject.objects.filter(study_type=study_type).order_by('-created_at')[:10]
    
    context = {
        'study_type': study_type,
        'projects': projects,
        'projects_count': StudyProject.objects.filter(study_type=study_type).count(),
    }
    return render(request, 'etudes/study_type_detail.html', context)

@login_required
def study_type_edit_view(request, type_id):
    """Edit study type"""
    study_type = get_object_or_404(StudyType, id=type_id)
    
    if request.method == 'POST':
        form = StudyTypeForm(request.POST, instance=study_type)
        if form.is_valid():
            form.save()
            messages.success(request, 'Type d\'étude mis à jour avec succès!')
            return redirect('etudes:study_type_detail', type_id=study_type.id)
    else:
        form = StudyTypeForm(instance=study_type)
    
    return render(request, 'etudes/study_type_form.html', {
        'form': form,
        'study_type': study_type,
        'title': f'Modifier {study_type.name}'
    })

@login_required
@require_http_methods(["POST"])
def study_type_toggle_active_view(request, type_id):
    """Toggle study type active status"""
    study_type = get_object_or_404(StudyType, id=type_id)
    study_type.is_active = not study_type.is_active
    study_type.save()
    
    status = "activé" if study_type.is_active else "désactivé"
    messages.success(request, f'Type d\'étude {study_type.name} {status}.')
    
    return JsonResponse({'success': True, 'is_active': study_type.is_active})

# Project Views

@login_required
def project_list_view(request):
    """List all projects with search and filtering"""
    form = ProjectSearchForm(request.GET)
    projects = StudyProject.objects.select_related('client', 'project_manager', 'study_type').all()
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        status = form.cleaned_data.get('status')
        client = form.cleaned_data.get('client')
        project_manager = form.cleaned_data.get('project_manager')
        priority = form.cleaned_data.get('priority')
        
        if search:
            projects = projects.filter(
                Q(title__icontains=search) |
                Q(reference__icontains=search) |
                Q(client__name__icontains=search)
            )
        
        if status:
            projects = projects.filter(status=status)
        
        if client:
            projects = projects.filter(client=client)
        
        if project_manager:
            projects = projects.filter(project_manager=project_manager)
        
        if priority:
            projects = projects.filter(priority=priority)
    
    # Annotate with progress and financial data
    projects = projects.annotate(
        phases_count=Count('phases'),
        completed_phases=Count('phases', filter=Q(phases__status='termine'))
    ).order_by('-start_date')
    
    paginator = Paginator(projects, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
    }
    return render(request, 'etudes/project_list.html', context)

@login_required
def project_create_view(request):
    """Create new project"""
    if request.method == 'POST':
        form = StudyProjectForm(request.POST)
        if form.is_valid():
            project = form.save()
            messages.success(request, f'Projet {project.title} créé avec succès!')
            return redirect('etudes:project_detail', project_id=project.id)
    else:
        form = StudyProjectForm()
    
    return render(request, 'etudes/project_form.html', {
        'form': form,
        'title': 'Nouveau Projet d\'Étude'
    })

@login_required
def project_detail_view(request, project_id):
    """View project details"""
    project = get_object_or_404(StudyProject, id=project_id)
    
    # Get related data
    phases = project.phases.all().order_by('order')
    team_members = project.team_members.filter(is_active=True).select_related('engineer')
    milestones = project.milestones.all().order_by('planned_date')
    recent_expenses = project.expenses.order_by('-expense_date')[:5]
    
    # Calculate statistics
    total_phases = phases.count()
    completed_phases = phases.filter(status='termine').count()
    progress_percentage = (completed_phases / total_phases * 100) if total_phases > 0 else 0
    
    context = {
        'project': project,
        'phases': phases,
        'team_members': team_members,
        'milestones': milestones,
        'recent_expenses': recent_expenses,
        'progress_percentage': progress_percentage,
    }
    return render(request, 'etudes/project_detail.html', context)

@login_required
def project_edit_view(request, project_id):
    """Edit project"""
    project = get_object_or_404(StudyProject, id=project_id)
    
    if request.method == 'POST':
        form = StudyProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Projet mis à jour avec succès!')
            return redirect('etudes:project_detail', project_id=project.id)
    else:
        form = StudyProjectForm(instance=project)
    
    return render(request, 'etudes/project_form.html', {
        'form': form,
        'project': project,
        'title': f'Modifier {project.title}'
    })

@login_required
@require_http_methods(["POST"])
def project_delete_view(request, project_id):
    """Delete project"""
    project = get_object_or_404(StudyProject, id=project_id)
    
    # Check if project can be deleted
    if project.total_invoiced > 0:
        return JsonResponse({
            'success': False,
            'error': 'Impossible de supprimer un projet avec des factures émises.'
        })
    
    project_title = project.title
    project.delete()
    messages.success(request, f'Projet {project_title} supprimé avec succès!')
    return redirect('etudes:project_list')

# Project Phase Views

@login_required
def project_phase_add_view(request, project_id):
    """Add phase to project"""
    project = get_object_or_404(StudyProject, id=project_id)
    
    if request.method == 'POST':
        form = ProjectPhaseForm(project, request.POST)
        if form.is_valid():
            phase = form.save(commit=False)
            phase.project = project
            phase.save()
            messages.success(request, f'Phase {phase.name} ajoutée avec succès!')
            return redirect('etudes:project_detail', project_id=project.id)
    else:
        form = ProjectPhaseForm(project)
    
    return render(request, 'etudes/project_phase_form.html', {
        'form': form,
        'project': project,
        'title': 'Nouvelle Phase'
    })

@login_required
def project_phase_detail_view(request, phase_id):
    """View phase details"""
    phase = get_object_or_404(ProjectPhase, id=phase_id)
    
    # Get deliverables
    deliverables = phase.deliverables.all().order_by('due_date')
    
    context = {
        'phase': phase,
        'deliverables': deliverables,
    }
    return render(request, 'etudes/project_phase_detail.html', context)

@login_required
def project_phase_edit_view(request, phase_id):
    """Edit project phase"""
    phase = get_object_or_404(ProjectPhase, id=phase_id)
    
    if request.method == 'POST':
        form = ProjectPhaseForm(phase.project, request.POST, instance=phase)
        if form.is_valid():
            form.save()
            messages.success(request, 'Phase mise à jour avec succès!')
            return redirect('etudes:project_phase_detail', phase_id=phase.id)
    else:
        form = ProjectPhaseForm(phase.project, instance=phase)
    
    return render(request, 'etudes/project_phase_form.html', {
        'form': form,
        'phase': phase,
        'project': phase.project,
        'title': f'Modifier {phase.name}'
    })

@login_required
@require_http_methods(["POST"])
def project_phase_delete_view(request, phase_id):
    """Delete project phase"""
    phase = get_object_or_404(ProjectPhase, id=phase_id)
    project_id = phase.project.id
    
    # Check if phase can be deleted
    if phase.deliverables.exists():
        return JsonResponse({
            'success': False,
            'error': 'Impossible de supprimer une phase avec des livrables.'
        })
    
    phase_name = phase.name
    phase.delete()
    messages.success(request, f'Phase {phase_name} supprimée avec succès!')
    return redirect('etudes:project_detail', project_id=project_id)

@login_required
@require_http_methods(["POST"])
def project_phase_start_view(request, phase_id):
    """Start project phase"""
    phase = get_object_or_404(ProjectPhase, id=phase_id)
    
    if not phase.can_start():
        return JsonResponse({
            'success': False,
            'error': 'Cette phase ne peut pas démarrer (ingénieur non assigné).'
        })
    
    phase.status = 'en_cours'
    if not phase.actual_start_date:
        phase.actual_start_date = timezone.now().date()
    phase.save()
    
    messages.success(request, f'Phase {phase.name} démarrée.')
    return JsonResponse({'success': True})

@login_required
@require_http_methods(["POST"])
def project_phase_complete_view(request, phase_id):
    """Complete project phase"""
    phase = get_object_or_404(ProjectPhase, id=phase_id)
    
    if not phase.can_complete():
        return JsonResponse({
            'success': False,
            'error': 'Cette phase ne peut pas être terminée (livrables en attente).'
        })
    
    phase.status = 'termine'
    if not phase.actual_end_date:
        phase.actual_end_date = timezone.now().date()
    phase.save()
    
    messages.success(request, f'Phase {phase.name} terminée.')
    return JsonResponse({'success': True})

# Deliverable Views

@login_required
def deliverable_add_view(request, phase_id):
    """Add deliverable to phase"""
    phase = get_object_or_404(ProjectPhase, id=phase_id)
    
    if request.method == 'POST':
        form = DeliverableForm(request.POST, request.FILES)
        if form.is_valid():
            deliverable = form.save(commit=False)
            deliverable.phase = phase
            deliverable.save()
            messages.success(request, f'Livrable {deliverable.name} ajouté avec succès!')
            return redirect('etudes:project_phase_detail', phase_id=phase.id)
    else:
        form = DeliverableForm()
    
    return render(request, 'etudes/deliverable_form.html', {
        'form': form,
        'phase': phase,
        'title': 'Nouveau Livrable'
    })

@login_required
def deliverable_detail_view(request, deliverable_id):
    """View deliverable details"""
    deliverable = get_object_or_404(Deliverable, id=deliverable_id)
    
    context = {
        'deliverable': deliverable,
    }
    return render(request, 'etudes/deliverable_detail.html', context)

@login_required
def deliverable_edit_view(request, deliverable_id):
    """Edit deliverable"""
    deliverable = get_object_or_404(Deliverable, id=deliverable_id)
    
    if request.method == 'POST':
        form = DeliverableForm(request.POST, request.FILES, instance=deliverable)
        if form.is_valid():
            form.save()
            messages.success(request, 'Livrable mis à jour avec succès!')
            return redirect('etudes:deliverable_detail', deliverable_id=deliverable.id)
    else:
        form = DeliverableForm(instance=deliverable)
    
    return render(request, 'etudes/deliverable_form.html', {
        'form': form,
        'deliverable': deliverable,
        'phase': deliverable.phase,
        'title': f'Modifier {deliverable.name}'
    })

@login_required
@require_http_methods(["POST"])
def deliverable_delete_view(request, deliverable_id):
    """Delete deliverable"""
    deliverable = get_object_or_404(Deliverable, id=deliverable_id)
    phase_id = deliverable.phase.id
    
    deliverable_name = deliverable.name
    deliverable.delete()
    messages.success(request, f'Livrable {deliverable_name} supprimé avec succès!')
    return redirect('etudes:project_phase_detail', phase_id=phase_id)

@login_required
@require_http_methods(["POST"])
def deliverable_submit_view(request, deliverable_id):
    """Submit deliverable for review"""
    deliverable = get_object_or_404(Deliverable, id=deliverable_id)
    
    deliverable.submit()
    messages.success(request, f'Livrable {deliverable.name} soumis pour révision.')
    return JsonResponse({'success': True})

@login_required
@require_http_methods(["POST"])
def deliverable_approve_view(request, deliverable_id):
    """Approve deliverable"""
    deliverable = get_object_or_404(Deliverable, id=deliverable_id)
    
    deliverable.approve(reviewer=request.user)
    messages.success(request, f'Livrable {deliverable.name} approuvé.')
    return JsonResponse({'success': True})

@login_required
@require_http_methods(["POST"])
def deliverable_reject_view(request, deliverable_id):
    """Reject deliverable"""
    deliverable = get_object_or_404(Deliverable, id=deliverable_id)
    comments = request.POST.get('comments', '')
    
    deliverable.reject(reviewer=request.user, comments=comments)
    messages.success(request, f'Livrable {deliverable.name} rejeté.')
    return JsonResponse({'success': True})

# Project Expense Views

@login_required
def project_expense_add_view(request, project_id):
    """Add expense to project"""
    project = get_object_or_404(StudyProject, id=project_id)
    
    if request.method == 'POST':
        form = ProjectExpenseForm(project, request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.project = project
            expense.save()
            messages.success(request, 'Dépense ajoutée avec succès!')
            return redirect('etudes:project_detail', project_id=project.id)
    else:
        form = ProjectExpenseForm(project)
    
    return render(request, 'etudes/project_expense_form.html', {
        'form': form,
        'project': project,
        'title': 'Nouvelle Dépense'
    })

@login_required
def project_expense_edit_view(request, expense_id):
    """Edit project expense"""
    expense = get_object_or_404(ProjectExpense, id=expense_id)
    
    if request.method == 'POST':
        form = ProjectExpenseForm(expense.project, request.POST, request.FILES, instance=expense)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dépense mise à jour avec succès!')
            return redirect('etudes:project_detail', project_id=expense.project.id)
    else:
        form = ProjectExpenseForm(expense.project, instance=expense)
    
    return render(request, 'etudes/project_expense_form.html', {
        'form': form,
        'expense': expense,
        'project': expense.project,
        'title': 'Modifier Dépense'
    })

@login_required
@require_http_methods(["POST"])
def project_expense_delete_view(request, expense_id):
    """Delete project expense"""
    expense = get_object_or_404(ProjectExpense, id=expense_id)
    project_id = expense.project.id
    
    if expense.is_approved:
        return JsonResponse({
            'success': False,
            'error': 'Impossible de supprimer une dépense approuvée.'
        })
    
    expense.delete()
    messages.success(request, 'Dépense supprimée avec succès!')
    return redirect('etudes:project_detail', project_id=project_id)

@login_required
@require_http_methods(["POST"])
def project_expense_approve_view(request, expense_id):
    """Approve project expense"""
    expense = get_object_or_404(ProjectExpense, id=expense_id)
    
    expense.is_approved = True
    expense.approved_by = request.user
    expense.approved_date = timezone.now().date()
    expense.save()
    
    messages.success(request, 'Dépense approuvée avec succès!')
    return JsonResponse({'success': True})

# Project Team Views

@login_required
def project_team_add_view(request, project_id):
    """Add team member to project"""
    project = get_object_or_404(StudyProject, id=project_id)
    
    if request.method == 'POST':
        form = ProjectTeamForm(project, request.POST)
        if form.is_valid():
            team_member = form.save(commit=False)
            team_member.project = project
            team_member.save()
            messages.success(request, f'Ingénieur {team_member.engineer} ajouté à l\'équipe!')
            return redirect('etudes:project_detail', project_id=project.id)
    else:
        form = ProjectTeamForm(project)
    
    return render(request, 'etudes/project_team_form.html', {
        'form': form,
        'project': project,
        'title': 'Ajouter Membre d\'Équipe'
    })

@login_required
def project_team_edit_view(request, team_id):
    """Edit team member"""
    team_member = get_object_or_404(ProjectTeam, id=team_id)
    
    if request.method == 'POST':
        form = ProjectTeamForm(team_member.project, request.POST, instance=team_member)
        if form.is_valid():
            form.save()
            messages.success(request, 'Membre d\'équipe mis à jour avec succès!')
            return redirect('etudes:project_detail', project_id=team_member.project.id)
    else:
        form = ProjectTeamForm(team_member.project, instance=team_member)
    
    return render(request, 'etudes/project_team_form.html', {
        'form': form,
        'team_member': team_member,
        'project': team_member.project,
        'title': 'Modifier Membre d\'Équipe'
    })

@login_required
@require_http_methods(["POST"])
def project_team_remove_view(request, team_id):
    """Remove team member from project"""
    team_member = get_object_or_404(ProjectTeam, id=team_id)
    project_id = team_member.project.id
    
    team_member.is_active = False
    team_member.end_date = timezone.now().date()
    team_member.save()
    
    messages.success(request, f'Ingénieur {team_member.engineer} retiré de l\'équipe.')
    return redirect('etudes:project_detail', project_id=project_id)

# Project Milestone Views

@login_required
def project_milestone_add_view(request, project_id):
    """Add milestone to project"""
    project = get_object_or_404(StudyProject, id=project_id)
    
    if request.method == 'POST':
        form = ProjectMilestoneForm(request.POST)
        if form.is_valid():
            milestone = form.save(commit=False)
            milestone.project = project
            milestone.save()
            messages.success(request, f'Jalon {milestone.name} ajouté avec succès!')
            return redirect('etudes:project_detail', project_id=project.id)
    else:
        form = ProjectMilestoneForm()
    
    return render(request, 'etudes/project_milestone_form.html', {
        'form': form,
        'project': project,
        'title': 'Nouveau Jalon'
    })

@login_required
def project_milestone_edit_view(request, milestone_id):
    """Edit project milestone"""
    milestone = get_object_or_404(ProjectMilestone, id=milestone_id)
    
    if request.method == 'POST':
        form = ProjectMilestoneForm(request.POST, instance=milestone)
        if form.is_valid():
            form.save()
            messages.success(request, 'Jalon mis à jour avec succès!')
            return redirect('etudes:project_detail', project_id=milestone.project.id)
    else:
        form = ProjectMilestoneForm(instance=milestone)
    
    return render(request, 'etudes/project_milestone_form.html', {
        'form': form,
        'milestone': milestone,
        'project': milestone.project,
        'title': f'Modifier {milestone.name}'
    })

@login_required
@require_http_methods(["POST"])
def project_milestone_delete_view(request, milestone_id):
    """Delete project milestone"""
    milestone = get_object_or_404(ProjectMilestone, id=milestone_id)
    project_id = milestone.project.id
    
    milestone_name = milestone.name
    milestone.delete()
    messages.success(request, f'Jalon {milestone_name} supprimé avec succès!')
    return redirect('etudes:project_detail', project_id=project_id)

@login_required
@require_http_methods(["POST"])
def project_milestone_complete_view(request, milestone_id):
    """Complete project milestone"""
    milestone = get_object_or_404(ProjectMilestone, id=milestone_id)
    
    milestone.is_completed = True
    milestone.actual_date = timezone.now().date()
    milestone.save()
    
    messages.success(request, f'Jalon {milestone.name} marqué comme terminé.')
    return JsonResponse({'success': True})

# AJAX API Views

@login_required
def project_search_api(request):
    """AJAX endpoint for project search"""
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    projects = StudyProject.objects.filter(
        Q(title__icontains=query) |
        Q(reference__icontains=query) |
        Q(client__name__icontains=query)
    ).select_related('client')[:10]
    
    results = []
    for project in projects:
        results.append({
            'id': project.id,
            'text': f"{project.reference} - {project.title}",
            'client': project.client.name,
            'status': project.get_status_display(),
        })
    
    return JsonResponse({'results': results})

@login_required
def engineer_availability_api(request):
    """Check engineer availability for project assignment"""
    engineer_id = request.GET.get('engineer_id')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if not all([engineer_id, start_date, end_date]):
        return JsonResponse({'error': 'Paramètres manquants'})
    
    try:
        from apps.resources.models import Engineer
        engineer = Engineer.objects.get(id=engineer_id)
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    except (Engineer.DoesNotExist, ValueError):
        return JsonResponse({'error': 'Paramètres invalides'})
    
    # Check current workload
    overlapping_assignments = ProjectTeam.objects.filter(
        engineer=engineer,
        is_active=True,
        start_date__lte=end_date,
        end_date__gte=start_date
    )
    
    total_allocation = sum(assignment.allocation_percentage for assignment in overlapping_assignments)
    available_capacity = 100 - total_allocation
    
    return JsonResponse({
        'available': available_capacity > 0,
        'available_capacity': available_capacity,
        'current_projects': [
            {
                'project': assignment.project.title,
                'allocation': assignment.allocation_percentage
            }
            for assignment in overlapping_assignments
        ]
    })