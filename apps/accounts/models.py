"""
User accounts and profile management models
"""

from django.db import models
from django.contrib.auth.models import User
from apps.core.models import TimestampedModel


class UserRole(models.TextChoices):
    """User roles with specific permissions"""

    ADMIN = "administrateur", "Administrateur"
    FORMATION_MANAGER = "responsable_formation", "Responsable Formation"
    STUDIES_MANAGER = "responsable_etudes", "Responsable Études"
    ACCOUNTANT = "comptable", "Comptable"
    TRAINER = "formateur", "Formateur"
    ENGINEER = "ingenieur", "Ingénieur"
    MANAGER = "gestionnaire", "Gestionnaire"


class UserProfile(TimestampedModel):
    """Extended user profile with role and business-specific information"""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Utilisateur",
    )
    role = models.CharField(
        max_length=30, choices=UserRole.choices, verbose_name="Rôle"
    )
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    department = models.CharField(max_length=50, blank=True, verbose_name="Département")
    employee_id = models.CharField(
        max_length=20, blank=True, null=True, unique=True, verbose_name="N° Employé"
    )
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    notes = models.TextField(blank=True, verbose_name="Notes")

    # Login tracking
    last_login_ip = models.GenericIPAddressField(
        null=True, blank=True, verbose_name="Dernière IP"
    )
    login_count = models.PositiveIntegerField(
        default=0, verbose_name="Nombre de connexions"
    )

    class Meta:
        verbose_name = "Profil Utilisateur"
        verbose_name_plural = "Profils Utilisateurs"
        ordering = ["user__last_name", "user__first_name"]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.get_role_display()})"

    def get_full_name(self):
        return self.user.get_full_name() or self.user.username

    def has_permission(self, permission):
        """Check if user has specific permission based on role"""
        permissions_map = {
            "administrateur": ["all"],
            "responsable_formation": [
                "view_formations",
                "add_formations",
                "change_formations",
                "view_sessions",
                "add_sessions",
                "change_sessions",
                "view_enrollments",
                "add_enrollments",
                "change_enrollments",
                "view_trainers",
                "add_trainers",
                "change_trainers",
                "view_invoices_formation",
                "add_invoices_formation",
                "view_clients",
                "add_clients",
                "change_clients",
                "view_reports_formation",
            ],
            "responsable_etudes": [
                "view_projects",
                "add_projects",
                "change_projects",
                "view_phases",
                "add_phases",
                "change_phases",
                "view_deliverables",
                "add_deliverables",
                "change_deliverables",
                "view_engineers",
                "add_engineers",
                "change_engineers",
                "view_invoices_etudes",
                "add_invoices_etudes",
                "view_clients",
                "add_clients",
                "change_clients",
                "view_reports_etudes",
            ],
            "comptable": [
                "view_invoices",
                "add_invoices",
                "change_invoices",
                "view_payments",
                "add_payments",
                "change_payments",
                "view_expenses",
                "add_expenses",
                "change_expenses",
                "view_quotes",
                "add_quotes",
                "change_quotes",
                "view_clients",
                "change_clients",
                "view_financial_reports",
            ],
            "formateur": [
                "view_own_sessions",
                "change_own_sessions",
                "view_enrollments_own",
                "change_enrollments_own",
                "add_attestations_own",
            ],
            "ingenieur": [
                "view_own_projects",
                "change_own_projects",
                "view_deliverables_own",
                "add_deliverables_own",
            ],
            "gestionnaire": [
                "view_clients",
                "add_clients",
                "change_clients",
                "view_participants",
                "add_participants",
                "change_participants",
                "view_enrollments",
                "add_enrollments",
                "view_trainers",
                "view_engineers",
                "view_rooms",
            ],
        }

        if self.role == "administrateur":
            return True

        role_permissions = permissions_map.get(self.role, [])
        return permission in role_permissions

    def can_view_financial_data(self):
        """Check if user can view financial information"""
        return self.role in [
            "administrateur",
            "comptable",
            "responsable_formation",
            "responsable_etudes",
        ]

    def can_manage_users(self):
        """Check if user can manage other users"""
        return self.role == "administrateur"


class LoginHistory(TimestampedModel):
    """Track user login history for security and audit purposes"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur")
    ip_address = models.GenericIPAddressField(verbose_name="Adresse IP")
    user_agent = models.TextField(blank=True, verbose_name="User Agent")
    success = models.BooleanField(default=True, verbose_name="Succès")
    session_key = models.CharField(
        max_length=40, blank=True, verbose_name="Clé de session"
    )

    class Meta:
        verbose_name = "Historique de Connexion"
        verbose_name_plural = "Historiques de Connexion"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.ip_address} - {self.created_at}"


class PasswordPolicy(models.Model):
    """Password policy configuration"""

    min_length = models.PositiveIntegerField(
        default=8, verbose_name="Longueur minimale"
    )
    require_uppercase = models.BooleanField(
        default=True, verbose_name="Majuscule requise"
    )
    require_lowercase = models.BooleanField(
        default=True, verbose_name="Minuscule requise"
    )
    require_digits = models.BooleanField(default=True, verbose_name="Chiffre requis")
    require_symbols = models.BooleanField(default=False, verbose_name="Symbole requis")
    max_age_days = models.PositiveIntegerField(
        default=90, verbose_name="Validité (jours)"
    )
    history_count = models.PositiveIntegerField(
        default=5, verbose_name="Historique mots de passe"
    )

    class Meta:
        verbose_name = "Politique de Mot de Passe"
        verbose_name_plural = "Politiques de Mot de Passe"

    def __str__(self):
        return f"Politique: {self.min_length} caractères min"

    @classmethod
    def get_current_policy(cls):
        """Get the current password policy"""
        return cls.objects.first() or cls()
