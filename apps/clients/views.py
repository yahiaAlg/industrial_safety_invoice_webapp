"""
Views for client and participant management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Client, Participant, ClientContact, ClientInteraction
from .forms import ClientForm, ParticipantForm, ClientContactForm, ClientInteractionForm, ParticipantSearchForm

@login_required
def client_list_view(request):
    """List all clients with search and filtering"""
    search_query = request.GET.get('search', '')
    client_type_filter = request.GET.get('type', '')
    status_filter = request.GET.get('status', '')
    
    clients = Client.objects.all()
    
    if search_query:
        clients = clients.filter(
            Q(name__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(industry__icontains=search_query)
        )
    
    if client_type_filter:
        clients = clients.filter(client_type=client_type_filter)
    
    if status_filter == 'active':
        clients = clients.filter(is_active=True)
    elif status_filter == 'inactive':
        clients = clients.filter(is_active=False)
    
    # Annotate with counts
    clients = clients.annotate(
        participants_count=Count('participant'),
        total_invoiced=Sum('invoice__total_amount')
    ).order_by('name')
    
    paginator = Paginator(clients, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'client_type_filter': client_type_filter,
        'status_filter': status_filter,
        'client_types': Client.ClientType.choices,
    }
    return render(request, 'clients/client_list.html', context)

@login_required
def client_create_view(request):
    """Create new client"""
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            messages.success(request, f'Client {client.name} créé avec succès!')
            return redirect('clients:client_detail', client_id=client.id)
    else:
        form = ClientForm()
    
    return render(request, 'clients/client_form.html', {
        'form': form,
        'title': 'Nouveau Client'
    })

@login_required
def client_detail_view(request, client_id):
    """View client details"""
    client = get_object_or_404(Client, id=client_id)
    
    # Get related data
    participants = client.participant_set.filter(is_active=True)[:10]
    contacts = client.contacts.all()
    recent_interactions = client.interactions.order_by('-created_at')[:5]
    
    # Financial summary
    from apps.financial.models import Invoice
    invoices = Invoice.objects.filter(client=client)
    total_invoiced = invoices.aggregate(total=Sum('total_amount'))['total'] or 0
    
    context = {
        'client': client,
        'participants': participants,
        'contacts': contacts,
        'recent_interactions': recent_interactions,
        'total_invoiced': total_invoiced,
        'invoices_count': invoices.count(),
    }
    return render(request, 'clients/client_detail.html', context)

@login_required
def client_edit_view(request, client_id):
    """Edit client"""
    client = get_object_or_404(Client, id=client_id)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client mis à jour avec succès!')
            return redirect('clients:client_detail', client_id=client.id)
    else:
        form = ClientForm(instance=client)
    
    return render(request, 'clients/client_form.html', {
        'form': form,
        'client': client,
        'title': f'Modifier {client.name}'
    })

@login_required
@require_http_methods(["POST"])
def client_toggle_active_view(request, client_id):
    """Toggle client active status"""
    client = get_object_or_404(Client, id=client_id)
    client.is_active = not client.is_active
    client.save()
    
    status = "activé" if client.is_active else "désactivé"
    messages.success(request, f'Client {client.name} {status}.')
    
    return JsonResponse({'success': True, 'is_active': client.is_active})

@login_required
def client_contact_add_view(request, client_id):
    """Add contact to client"""
    client = get_object_or_404(Client, id=client_id)
    
    if request.method == 'POST':
        form = ClientContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.client = client
            contact.save()
            messages.success(request, 'Contact ajouté avec succès!')
            return redirect('clients:client_detail', client_id=client.id)
    else:
        form = ClientContactForm()
    
    return render(request, 'clients/contact_form.html', {
        'form': form,
        'client': client,
        'title': 'Nouveau Contact'
    })

@login_required
def client_contact_edit_view(request, contact_id):
    """Edit client contact"""
    contact = get_object_or_404(ClientContact, id=contact_id)
    
    if request.method == 'POST':
        form = ClientContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contact mis à jour avec succès!')
            return redirect('clients:client_detail', client_id=contact.client.id)
    else:
        form = ClientContactForm(instance=contact)
    
    return render(request, 'clients/contact_form.html', {
        'form': form,
        'contact': contact,
        'client': contact.client,
        'title': 'Modifier Contact'
    })

@login_required
@require_http_methods(["POST"])
def client_contact_delete_view(request, contact_id):
    """Delete client contact"""
    contact = get_object_or_404(ClientContact, id=contact_id)
    client_id = contact.client.id
    contact.delete()
    messages.success(request, 'Contact supprimé avec succès!')
    return redirect('clients:client_detail', client_id=client_id)

@login_required
def client_interaction_add_view(request, client_id):
    """Add interaction to client"""
    client = get_object_or_404(Client, id=client_id)
    
    if request.method == 'POST':
        form = ClientInteractionForm(request.POST)
        if form.is_valid():
            interaction = form.save(commit=False)
            interaction.client = client
            interaction.save()
            messages.success(request, 'Interaction enregistrée avec succès!')
            return redirect('clients:client_detail', client_id=client.id)
    else:
        form = ClientInteractionForm()
    
    return render(request, 'clients/interaction_form.html', {
        'form': form,
        'client': client,
        'title': 'Nouvelle Interaction'
    })

@login_required
def client_interaction_edit_view(request, interaction_id):
    """Edit client interaction"""
    interaction = get_object_or_404(ClientInteraction, id=interaction_id)
    
    if request.method == 'POST':
        form = ClientInteractionForm(request.POST, instance=interaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Interaction mise à jour avec succès!')
            return redirect('clients:client_detail', client_id=interaction.client.id)
    else:
        form = ClientInteractionForm(instance=interaction)
    
    return render(request, 'clients/interaction_form.html', {
        'form': form,
        'interaction': interaction,
        'client': interaction.client,
        'title': 'Modifier Interaction'
    })

@login_required
@require_http_methods(["POST"])
def client_interaction_delete_view(request, interaction_id):
    """Delete client interaction"""
    interaction = get_object_or_404(ClientInteraction, id=interaction_id)
    client_id = interaction.client.id
    interaction.delete()
    messages.success(request, 'Interaction supprimée avec succès!')
    return redirect('clients:client_detail', client_id=client_id)

# Participant Views

@login_required
def participant_list_view(request):
    """List all participants with search and filtering"""
    form = ParticipantSearchForm(request.GET)
    participants = Participant.objects.select_related('company').all()
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        company = form.cleaned_data.get('company')
        city = form.cleaned_data.get('city')
        is_active = form.cleaned_data.get('is_active')
        
        if search:
            participants = participants.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search) |
                Q(participant_id__icontains=search)
            )
        
        if company:
            participants = participants.filter(company=company)
        
        if city:
            participants = participants.filter(city__icontains=city)
        
        if is_active == 'true':
            participants = participants.filter(is_active=True)
        elif is_active == 'false':
            participants = participants.filter(is_active=False)
    
    participants = participants.order_by('last_name', 'first_name')
    
    paginator = Paginator(participants, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
    }
    return render(request, 'clients/participant_list.html', context)

@login_required
def participant_create_view(request):
    """Create new participant"""
    if request.method == 'POST':
        form = ParticipantForm(request.POST)
        if form.is_valid():
            participant = form.save()
            messages.success(request, f'Participant {participant.get_full_name()} créé avec succès!')
            return redirect('clients:participant_detail', participant_id=participant.id)
    else:
        form = ParticipantForm()
    
    return render(request, 'clients/participant_form.html', {
        'form': form,
        'title': 'Nouveau Participant'
    })

@login_required
def participant_detail_view(request, participant_id):
    """View participant details"""
    participant = get_object_or_404(Participant, id=participant_id)
    
    # Get enrollment history
    from apps.formations.models import Enrollment
    enrollments = Enrollment.objects.filter(participant=participant).select_related(
        'session', 'session__formation'
    ).order_by('-created_at')[:10]
    
    context = {
        'participant': participant,
        'enrollments': enrollments,
    }
    return render(request, 'clients/participant_detail.html', context)

@login_required
def participant_edit_view(request, participant_id):
    """Edit participant"""
    participant = get_object_or_404(Participant, id=participant_id)
    
    if request.method == 'POST':
        form = ParticipantForm(request.POST, instance=participant)
        if form.is_valid():
            form.save()
            messages.success(request, 'Participant mis à jour avec succès!')
            return redirect('clients:participant_detail', participant_id=participant.id)
    else:
        form = ParticipantForm(instance=participant)
    
    return render(request, 'clients/participant_form.html', {
        'form': form,
        'participant': participant,
        'title': f'Modifier {participant.get_full_name()}'
    })

@login_required
@require_http_methods(["POST"])
def participant_toggle_active_view(request, participant_id):
    """Toggle participant active status"""
    participant = get_object_or_404(Participant, id=participant_id)
    participant.is_active = not participant.is_active
    participant.save()
    
    status = "activé" if participant.is_active else "désactivé"
    messages.success(request, f'Participant {participant.get_full_name()} {status}.')
    
    return JsonResponse({'success': True, 'is_active': participant.is_active})

# AJAX API Views

@login_required
def participant_search_api(request):
    """AJAX endpoint for participant search"""
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    participants = Participant.objects.filter(
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query) |
        Q(email__icontains=query) |
        Q(participant_id__icontains=query),
        is_active=True
    ).select_related('company')[:10]
    
    results = []
    for participant in participants:
        results.append({
            'id': participant.id,
            'text': participant.get_display_name(),
            'email': participant.email,
            'phone': participant.get_primary_contact(),
            'company': participant.company.name if participant.company else '',
        })
    
    return JsonResponse({'results': results})

@login_required
def client_search_api(request):
    """AJAX endpoint for client search"""
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    clients = Client.objects.filter(
        Q(name__icontains=query) |
        Q(contact_person__icontains=query),
        is_active=True
    )[:10]
    
    results = []
    for client in clients:
        results.append({
            'id': client.id,
            'text': client.name,
            'contact': client.get_contact_info(),
            'type': client.get_client_type_display(),
        })
    
    return JsonResponse({'results': results})