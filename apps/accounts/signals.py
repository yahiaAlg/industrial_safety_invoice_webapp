"""
Signals for user account management
"""

from django.db.models.signals import post_save
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile, LoginHistory


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create UserProfile when User is created"""
    if created:
        UserProfile.objects.create(user=instance, role="gestionnaire")  # Default role


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save UserProfile when User is saved"""
    if hasattr(instance, "profile"):
        instance.profile.save()


@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    """Log user login activity"""
    # Get IP address
    ip_address = request.META.get("REMOTE_ADDR")
    if request.META.get("HTTP_X_FORWARDED_FOR"):
        ip_address = request.META.get("HTTP_X_FORWARDED_FOR").split(",")[0].strip()

    # Get user agent
    user_agent = request.META.get("HTTP_USER_AGENT", "")

    # Create login history entry
    LoginHistory.objects.create(
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
        session_key=request.session.session_key,
        success=True,
    )

    # Update profile last login info
    if hasattr(user, "profile"):
        profile = user.profile
        profile.last_login_ip = ip_address
        profile.login_count += 1
        profile.save()
