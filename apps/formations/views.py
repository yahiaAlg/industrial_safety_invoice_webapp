"""
Views for formations management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import datetime, timedelta

from .models import Formation, FormationCategory, Session, TrainingRoom, Enrollment, SessionMaterial
from .forms import (
    FormationForm, SessionForm, TrainingRoomForm, EnrollmentForm, 
    AttendanceForm, SessionMaterialForm, FormationSearchForm
)

@login_required
def formation_list_view(request):
    """List all formations with search and filtering"""
    form = FormationSearchForm(request.GET)
    formations = Formation.objects.select_related('category').all()
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        category = form.cleaned_data.get('category')
        is_active = form.cleaned_data.get('is_active')
        
        if search:
            formations = formations.filter(
                Q(name__icontains=search) |
                Q(code__icontains=search) |
                Q(description__icontains=search)
            )
        
        if category:
            formations = formations.filter(category=category)
        
        if is_active == 'true':
            formations = formations.filter(is_active=True)
        elif is_active == 'false':
            formations = formations.filter(is_active=False)
    
    # Annotate with session counts
    formations = formations.annotate(
        sessions_count=Count('session'),
        active_sessions_count=Count('session', filter=Q(session__status__in=['planifiee', 'confirmee', 'en_cours']))
    ).order_by('name')
    
    paginator = Paginator(formations, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
    }
    return render(request, 'formations/formation_list.html', context)

@login_required
def formation_create_view(request):
    """Create new formation"""
    if request.method == 'POST':
        form = FormationForm(request.POST)
        if form.is_valid():
            formation = form.save()
            messages.success(request, f'Formation {formation.name} créée avec succès!')
            return redirect('formations:formation_detail', formation_id=formation.id)
    else:
        form = FormationForm()
    
    return render(request, 'formations/formation_form.html', {
        'form': form,
        'title': 'Nouvelle Formation'
    })

@login_required
def formation_detail_view(request, formation_id):
    """View formation details"""
    formation = get_object_or_404(Formation, id=formation_id)
    
    # Get related sessions
    sessions = formation.session_set.all().order_by('-start_date')[:10]
    
    # Statistics
    total_sessions = formation.session_set.count()
    completed_sessions = formation.session_set.filter(status='terminee').count()
    total_participants = Enrollment.objects.filter(
        session__formation=formation,
        status='presente'
    ).count()
    
    context = {
        'formation': formation,
        'sessions': sessions,
        'total_sessions': total_sessions,
        'completed_sessions': completed_sessions,
        'total_participants': total_participants,
    }
    return render(request, 'formations/formation_detail.html', context)

@login_required
def formation_edit_view(request, formation_id):
    """Edit formation"""
    formation = get_object_or_404(Formation, id=formation_id)
    
    if request.method == 'POST':
        form = FormationForm(request.POST, instance=formation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Formation mise à jour avec succès!')
            return redirect('formations:formation_detail', formation_id=formation.id)
    else:
        form = FormationForm(instance=formation)
    
    return render(request, 'formations/formation_form.html', {
        'form': form,
        'formation': formation,
        'title': f'Modifier {formation.name}'
    })

@login_required
@require_http_methods(["POST"])
def formation_toggle_active_view(request, formation_id):
    """Toggle formation active status"""
    formation = get_object_or_404(Formation, id=formation_id)
    
    # Check if has active sessions
    if formation.is_active and formation.active_sessions_count > 0:
        return JsonResponse({
            'success': False,
            'error': 'Impossible de désactiver une formation avec des sessions actives.'
        })
    
    formation.is_active = not formation.is_active
    formation.save()
    
    status = "activée" if formation.is_active else "désactivée"
    messages.success(request, f'Formation {formation.name} {status}.')
    
    return JsonResponse({'success': True, 'is_active': formation.is_active})

# Session Views

@login_required
def session_list_view(request):
    """List all sessions with filtering"""
    status_filter = request.GET.get('status', '')
    formation_filter = request.GET.get('formation', '')
    trainer_filter = request.GET.get('trainer', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    sessions = Session.objects.select_related('formation', 'trainer', 'room').all()
    
    if status_filter:
        sessions = sessions.filter(status=status_filter)
    
    if formation_filter:
        sessions = sessions.filter(formation_id=formation_filter)
    
    if trainer_filter:
        sessions = sessions.filter(trainer_id=trainer_filter)
    
    if date_from:
        sessions = sessions.filter(start_date__gte=date_from)
    
    if date_to:
        sessions = sessions.filter(start_date__lte=date_to)
    
    # Annotate with enrollment count
    sessions = sessions.annotate(
        enrolled_count=Count('enrollment', filter=Q(enrollment__status__in=['confirmee', 'presente']))
    ).order_by('-start_date')
    
    paginator = Paginator(sessions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    formations = Formation.objects.filter(is_active=True).order_by('name')
    from apps.resources.models import Trainer
    trainers = Trainer.objects.filter(is_active=True).order_by('user__last_name')
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'formation_filter': formation_filter,
        'trainer_filter': trainer_filter,
        'date_from': date_from,
        'date_to': date_to,
        'formations': formations,
        'trainers': trainers,
        'status_choices': Session._meta.get_field('status').choices,
    }
    return render(request, 'formations/session_list.html', context)

@login_required
def session_create_view(request):
    """Create new session"""
    if request.method == 'POST':
        form = SessionForm(request.POST)
        if form.is_valid():
            session = form.save()
            messages.success(request, f'Session {session.reference} créée avec succès!')
            return redirect('formations:session_detail', session_id=session.id)
    else:
        form = SessionForm()
        # Pre-fill formation if provided
        formation_id = request.GET.get('formation')
        if formation_id:
            try:
                formation = Formation.objects.get(id=formation_id)
                form.fields['formation'].initial = formation
            except Formation.DoesNotExist:
                pass
    
    return render(request, 'formations/session_form.html', {
        'form': form,
        'title': 'Nouvelle Session'
    })

@login_required
def session_detail_view(request, session_id):
    """View session details"""
    session = get_object_or_404(Session, id=session_id)
    
    # Get enrollments
    enrollments = session.enrollment_set.select_related('participant').order_by('participant__last_name')
    
    # Get materials
    materials = session.materials.all()
    
    # Statistics
    present_count = enrollments.filter(status='presente').count()
    absent_count = enrollments.filter(status='absente').count()
    
    context = {
        'session': session,
        'enrollments': enrollments,
        'materials': materials,
        'present_count': present_count,
        'absent_count': absent_count,
    }
    return render(request, 'formations/session_detail.html', context)

@login_required
def session_edit_view(request, session_id):
    """Edit session"""
    session = get_object_or_404(Session, id=session_id)
    
    if request.method == 'POST':
        form = SessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, 'Session mise à jour avec succès!')
            return redirect('formations:session_detail', session_id=session.id)
    else:
        form = SessionForm(instance=session)
    
    return render(request, 'formations/session_form.html', {
        'form': form,
        'session': session,
        'title': f'Modifier {session.reference}'
    })

@login_required
@require_http_methods(["POST"])
def session_cancel_view(request, session_id):
    """Cancel session"""
    session = get_object_or_404(Session, id=session_id)
    
    if not session.can_be_cancelled():
        return JsonResponse({
            'success': False,
            'error': 'Cette session ne peut pas être annulée (participants inscrits).'
        })
    
    session.status = 'annulee'
    session.save()
    
    messages.success(request, f'Session {session.reference} annulée.')
    return JsonResponse({'success': True})

@login_required
@require_http_methods(["POST"])
def session_start_view(request, session_id):
    """Start session"""
    session = get_object_or_404(Session, id=session_id)
    
    if not session.can_start():
        return JsonResponse({
            'success': False,
            'error': 'Cette session ne peut pas démarrer (formateur ou participants manquants).'
        })
    
    session.status = 'en_cours'
    session.save()
    
    messages.success(request, f'Session {session.reference} démarrée.')
    return JsonResponse({'success': True})

@login_required
@require_http_methods(["POST"])
def session_complete_view(request, session_id):
    """Complete session"""
    session = get_object_or_404(Session, id=session_id)
    
    session.status = 'terminee'
    session.save()
    
    # Auto-generate certificates for present participants
    present_enrollments = session.enrollment_set.filter(status='presente')
    for enrollment in present_enrollments:
        if enrollment.can_receive_certificate and not enrollment.certificate_issued:
            enrollment.save()  # Triggers certificate generation
    
    messages.success(request, f'Session {session.reference} terminée. Attestations générées.')
    return JsonResponse({'success': True})

# Enrollment Views

@login_required
def enrollment_create_view(request, session_id):
    """Enroll participant in session"""
    session = get_object_or_404(Session, id=session_id)
    
    if request.method == 'POST':
        form = EnrollmentForm(session, request.POST)
        if form.is_valid():
            enrollment = form.save(commit=False)
            enrollment.session = session
            enrollment.save()
            messages.success(request, f'Participant {enrollment.participant.get_full_name()} inscrit avec succès!')
            return redirect('formations:session_detail', session_id=session.id)
    else:
        form = EnrollmentForm(session)
    
    return render(request, 'formations/enrollment_form.html', {
        'form': form,
        'session': session,
        'title': f'Inscrire un participant - {session.reference}'
    })

@login_required
def enrollment_edit_view(request, enrollment_id):
    """Edit enrollment"""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    
    if request.method == 'POST':
        form = EnrollmentForm(enrollment.session, request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Inscription mise à jour avec succès!')
            return redirect('formations:session_detail', session_id=enrollment.session.id)
    else:
        form = EnrollmentForm(enrollment.session, instance=enrollment)
    
    return render(request, 'formations/enrollment_form.html', {
        'form': form,
        'enrollment': enrollment,
        'session': enrollment.session,
        'title': f'Modifier inscription - {enrollment.participant.get_full_name()}'
    })

@login_required
@require_http_methods(["POST"])
def enrollment_delete_view(request, enrollment_id):
    """Delete enrollment"""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    session_id = enrollment.session.id
    participant_name = enrollment.participant.get_full_name()
    
    enrollment.delete()
    messages.success(request, f'Inscription de {participant_name} supprimée.')
    return redirect('formations:session_detail', session_id=session_id)

@login_required
def session_attendance_view(request, session_id):
    """Mark attendance for session"""
    session = get_object_or_404(Session, id=session_id)
    enrollments = session.enrollment_set.select_related('participant').order_by('participant__last_name')
    
    if request.method == 'POST':
        # Process attendance forms
        for enrollment in enrollments:
            form = AttendanceForm(request.POST, instance=enrollment, prefix=str(enrollment.id))
            if form.is_valid():
                form.save()
        
        messages.success(request, 'Présences enregistrées avec succès!')
        return redirect('formations:session_detail', session_id=session.id)
    
    # Create forms for each enrollment
    forms = []
    for enrollment in enrollments:
        form = AttendanceForm(instance=enrollment, prefix=str(enrollment.id))
        forms.append((enrollment, form))
    
    context = {
        'session': session,
        'forms': forms,
    }
    return render(request, 'formations/session_attendance.html', context)

# Certificate Views

@login_required
def certificate_view(request, enrollment_id):
    """View certificate details"""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    
    if not enrollment.can_receive_certificate:
        messages.error(request, 'Ce participant ne peut pas recevoir d\'attestation.')
        return redirect('formations:session_detail', session_id=enrollment.session.id)
    
    context = {
        'enrollment': enrollment,
    }
    return render(request, 'formations/certificate_detail.html', context)

@login_required
def certificate_print_view(request, enrollment_id):
    """Print certificate"""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    
    if not enrollment.can_receive_certificate:
        messages.error(request, 'Ce participant ne peut pas recevoir d\'attestation.')
        return redirect('formations:session_detail', session_id=enrollment.session.id)
    
    context = {
        'enrollment': enrollment,
    }
    return render(request, 'formations/certificate_print.html', context)

@login_required
def certificates_bulk_view(request, session_id):
    """Generate certificates for all present participants"""
    session = get_object_or_404(Session, id=session_id)
    
    present_enrollments = session.enrollment_set.filter(status='presente')
    certificates_generated = 0
    
    for enrollment in present_enrollments:
        if enrollment.can_receive_certificate and not enrollment.certificate_issued:
            enrollment.save()  # Triggers certificate generation
            certificates_generated += 1
    
    messages.success(request, f'{certificates_generated} attestations générées.')
    return redirect('formations:session_detail', session_id=session.id)

# Training Room Views

@login_required
def room_list_view(request):
    """List all training rooms"""
    rooms = TrainingRoom.objects.all().order_by('name')
    
    # Annotate with current bookings
    today = timezone.now().date()
    rooms = rooms.annotate(
        current_bookings=Count('session', filter=Q(
            session__start_date__lte=today,
            session__end_date__gte=today,
            session__status__in=['confirmee', 'en_cours']
        ))
    )
    
    context = {
        'rooms': rooms,
    }
    return render(request, 'formations/room_list.html', context)

@login_required
def room_create_view(request):
    """Create new training room"""
    if request.method == 'POST':
        form = TrainingRoomForm(request.POST)
        if form.is_valid():
            room = form.save()
            messages.success(request, f'Salle {room.name} créée avec succès!')
            return redirect('formations:room_detail', room_id=room.id)
    else:
        form = TrainingRoomForm()
    
    return render(request, 'formations/room_form.html', {
        'form': form,
        'title': 'Nouvelle Salle'
    })

@login_required
def room_detail_view(request, room_id):
    """View room details"""
    room = get_object_or_404(TrainingRoom, id=room_id)
    
    # Get upcoming bookings
    today = timezone.now().date()
    upcoming_sessions = Session.objects.filter(
        room=room,
        start_date__gte=today,
        status__in=['planifiee', 'confirmee', 'en_cours']
    ).order_by('start_date')[:10]
    
    context = {
        'room': room,
        'upcoming_sessions': upcoming_sessions,
    }
    return render(request, 'formations/room_detail.html', context)

@login_required
def room_edit_view(request, room_id):
    """Edit training room"""
    room = get_object_or_404(TrainingRoom, id=room_id)
    
    if request.method == 'POST':
        form = TrainingRoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, 'Salle mise à jour avec succès!')
            return redirect('formations:room_detail', room_id=room.id)
    else:
        form = TrainingRoomForm(instance=room)
    
    return render(request, 'formations/room_form.html', {
        'form': form,
        'room': room,
        'title': f'Modifier {room.name}'
    })

@login_required
def room_calendar_view(request, room_id):
    """View room booking calendar"""
    room = get_object_or_404(TrainingRoom, id=room_id)
    
    # Get sessions for calendar
    sessions = Session.objects.filter(
        room=room,
        status__in=['planifiee', 'confirmee', 'en_cours']
    ).select_related('formation')
    
    context = {
        'room': room,
        'sessions': sessions,
    }
    return render(request, 'formations/room_calendar.html', context)

# Session Material Views

@login_required
def session_material_add_view(request, session_id):
    """Add material to session"""
    session = get_object_or_404(Session, id=session_id)
    
    if request.method == 'POST':
        form = SessionMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.session = session
            material.save()
            messages.success(request, 'Support ajouté avec succès!')
            return redirect('formations:session_detail', session_id=session.id)
    else:
        form = SessionMaterialForm()
    
    return render(request, 'formations/material_form.html', {
        'form': form,
        'session': session,
        'title': 'Ajouter un support'
    })

@login_required
def session_material_edit_view(request, material_id):
    """Edit session material"""
    material = get_object_or_404(SessionMaterial, id=material_id)
    
    if request.method == 'POST':
        form = SessionMaterialForm(request.POST, request.FILES, instance=material)
        if form.is_valid():
            form.save()
            messages.success(request, 'Support mis à jour avec succès!')
            return redirect('formations:session_detail', session_id=material.session.id)
    else:
        form = SessionMaterialForm(instance=material)
    
    return render(request, 'formations/material_form.html', {
        'form': form,
        'material': material,
        'session': material.session,
        'title': 'Modifier le support'
    })

@login_required
@require_http_methods(["POST"])
def session_material_delete_view(request, material_id):
    """Delete session material"""
    material = get_object_or_404(SessionMaterial, id=material_id)
    session_id = material.session.id
    
    material.delete()
    messages.success(request, 'Support supprimé avec succès!')
    return redirect('formations:session_detail', session_id=session_id)

# AJAX API Views

@login_required
def session_availability_api(request):
    """Check trainer and room availability"""
    trainer_id = request.GET.get('trainer_id')
    room_id = request.GET.get('room_id')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    session_id = request.GET.get('session_id')  # For editing
    
    if not all([start_date, end_date]):
        return JsonResponse({'error': 'Dates requises'})
    
    try:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'error': 'Format de date invalide'})
    
    conflicts = []
    
    # Check trainer availability
    if trainer_id:
        from apps.resources.models import Trainer
        try:
            trainer = Trainer.objects.get(id=trainer_id)
            conflicting_sessions = Session.objects.filter(
                trainer=trainer,
                start_date__lte=end_date,
                end_date__gte=start_date,
                status__in=['planifiee', 'confirmee', 'en_cours']
            )
            
            if session_id:
                conflicting_sessions = conflicting_sessions.exclude(id=session_id)
            
            if conflicting_sessions.exists():
                conflicts.append(f"Formateur {trainer} non disponible")
        except Trainer.DoesNotExist:
            pass
    
    # Check room availability
    if room_id:
        try:
            room = TrainingRoom.objects.get(id=room_id)
            if not room.is_available(start_date, end_date):
                conflicts.append(f"Salle {room.name} non disponible")
        except TrainingRoom.DoesNotExist:
            pass
    
    return JsonResponse({
        'available': len(conflicts) == 0,
        'conflicts': conflicts
    })

@login_required
def formation_search_api(request):
    """AJAX endpoint for formation search"""
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    formations = Formation.objects.filter(
        Q(name__icontains=query) |
        Q(code__icontains=query),
        is_active=True
    )[:10]
    
    results = []
    for formation in formations:
        results.append({
            'id': formation.id,
            'text': f"{formation.code} - {formation.name}",
            'duration': f"{formation.duration_days} jours",
            'price': str(formation.price_per_participant),
        })
    
    return JsonResponse({'results': results})