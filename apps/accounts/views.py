"""
Views for user account management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse

from .models import UserProfile, LoginHistory
from .forms import LoginForm, UserProfileForm, UserCreateForm, ChangePasswordForm

def login_view(request):
    """Custom login view with enhanced security"""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                if user.is_active and hasattr(user, 'profile') and user.profile.is_active:
                    login(request, user)
                    messages.success(request, f'Bienvenue {user.get_full_name() or user.username}!')
                    return redirect('core:dashboard')
                else:
                    messages.error(request, 'Compte désactivé. Contactez l\'administrateur.')
            else:
                messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def profile_view(request):
    """View user profile information"""
    context = {
        'user': request.user,
        'profile': request.user.profile,
        'recent_logins': LoginHistory.objects.filter(
            user=request.user, success=True
        ).order_by('-created_at')[:10]
    }
    return render(request, 'accounts/profile.html', context)

@login_required
def profile_edit_view(request):
    """Edit user profile"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user.profile)
    
    return render(request, 'accounts/profile_edit.html', {'form': form})

@login_required
def change_password_view(request):
    """Change user password"""
    if request.method == 'POST':
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mot de passe changé avec succès!')
            return redirect('accounts:profile')
    else:
        form = ChangePasswordForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})

def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and hasattr(user, 'profile') and user.profile.role == 'administrateur'

@user_passes_test(is_admin)
def user_list_view(request):
    """List all users (admin only)"""
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    status_filter = request.GET.get('status', '')
    
    users = User.objects.select_related('profile').all()
    
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    if role_filter:
        users = users.filter(profile__role=role_filter)
    
    if status_filter == 'active':
        users = users.filter(profile__is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(profile__is_active=False)
    
    users = users.order_by('last_name', 'first_name')
    
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'role_filter': role_filter,
        'status_filter': status_filter,
        'roles': UserProfile.UserRole.choices,
    }
    return render(request, 'accounts/user_list.html', context)

@user_passes_test(is_admin)
def user_create_view(request):
    """Create new user (admin only)"""
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Utilisateur {user.username} créé avec succès!')
            return redirect('accounts:user_detail', user_id=user.id)
    else:
        form = UserCreateForm()
    
    return render(request, 'accounts/user_create.html', {'form': form})

@user_passes_test(is_admin)
def user_detail_view(request, user_id):
    """View user details (admin only)"""
    user = get_object_or_404(User, id=user_id)
    login_history = LoginHistory.objects.filter(user=user).order_by('-created_at')[:20]
    
    context = {
        'user_obj': user,
        'profile': user.profile,
        'login_history': login_history,
    }
    return render(request, 'accounts/user_detail.html', context)

@user_passes_test(is_admin)
def user_edit_view(request, user_id):
    """Edit user (admin only)"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Utilisateur mis à jour avec succès!')
            return redirect('accounts:user_detail', user_id=user.id)
    else:
        form = UserProfileForm(instance=user.profile)
    
    context = {
        'form': form,
        'user_obj': user,
    }
    return render(request, 'accounts/user_edit.html', context)

@user_passes_test(is_admin)
def user_toggle_active_view(request, user_id):
    """Toggle user active status (admin only)"""
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        user.profile.is_active = not user.profile.is_active
        user.profile.save()
        
        status = "activé" if user.profile.is_active else "désactivé"
        messages.success(request, f'Utilisateur {user.username} {status}.')
        
        return JsonResponse({'success': True, 'is_active': user.profile.is_active})
    
    return JsonResponse({'success': False})

@login_required
def login_history_view(request):
    """View login history for current user"""
    history = LoginHistory.objects.filter(user=request.user).order_by('-created_at')
    
    paginator = Paginator(history, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'accounts/login_history.html', {'page_obj': page_obj})