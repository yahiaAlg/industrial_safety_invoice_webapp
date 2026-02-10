"""
Core models for shared functionality across the application
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class TimestampedModel(models.Model):
    """Abstract model providing created_at and updated_at fields"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Date de modification")

    class Meta:
        abstract = True

class StatusChoices(models.TextChoices):
    """Common status choices across models"""
    DRAFT = 'brouillon', 'Brouillon'
    ACTIVE = 'actif', 'Actif'
    INACTIVE = 'inactif', 'Inactif'
    CANCELLED = 'annule', 'Annulé'
    COMPLETED = 'termine', 'Terminé'

class Currency(models.Model):
    """Currency model for multi-currency support"""
    code = models.CharField(max_length=3, primary_key=True, verbose_name="Code")
    name = models.CharField(max_length=50, verbose_name="Nom")
    symbol = models.CharField(max_length=10, verbose_name="Symbole")
    is_default = models.BooleanField(default=False, verbose_name="Par défaut")
    
    class Meta:
        verbose_name = "Devise"
        verbose_name_plural = "Devises"
    
    def __str__(self):
        return f"{self.code} - {self.name}"

class ActivityLog(models.Model):
    """Model to track user activities across the system"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Utilisateur")
    action = models.CharField(max_length=100, verbose_name="Action")
    content_type = models.CharField(max_length=50, verbose_name="Type d'objet")
    object_id = models.CharField(max_length=50, verbose_name="ID objet")
    description = models.TextField(verbose_name="Description")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="Adresse IP")
    timestamp = models.DateTimeField(default=timezone.now, verbose_name="Horodatage")
    
    class Meta:
        verbose_name = "Journal d'activité"
        verbose_name_plural = "Journal d'activités"
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user} - {self.action} - {self.timestamp}"