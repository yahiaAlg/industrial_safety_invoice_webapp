"""
Models for training formations management
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from apps.core.models import TimestampedModel, StatusChoices


class FormationCategory(models.Model):
    """Categories for organizing formations"""

    name = models.CharField(max_length=100, verbose_name="Nom")
    description = models.TextField(blank=True, verbose_name="Description")
    color = models.CharField(max_length=7, default="#007bff", verbose_name="Couleur")
    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        verbose_name = "Catégorie de Formation"
        verbose_name_plural = "Catégories de Formation"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Formation(TimestampedModel):
    """Training program/course definition"""

    name = models.CharField(max_length=200, verbose_name="Nom de la formation")
    code = models.CharField(max_length=20, unique=True, verbose_name="Code")
    category = models.ForeignKey(
        FormationCategory,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Catégorie",
    )

    # Content details
    description = models.TextField(verbose_name="Description")
    objectives = models.TextField(verbose_name="Objectifs pédagogiques")
    prerequisites = models.TextField(blank=True, verbose_name="Prérequis")
    target_audience = models.TextField(verbose_name="Public cible")

    # Duration and logistics
    duration_days = models.PositiveIntegerField(verbose_name="Durée (jours)")
    duration_hours = models.PositiveIntegerField(verbose_name="Durée (heures)")
    max_participants = models.PositiveIntegerField(
        default=20, verbose_name="Nombre max de participants"
    )
    min_participants = models.PositiveIntegerField(
        default=5, verbose_name="Nombre min de participants"
    )

    # Pricing
    price_per_participant = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Prix par participant (DA)"
    )
    group_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix forfaitaire groupe (DA)",
    )

    # Content and materials
    program_outline = models.TextField(verbose_name="Programme détaillé")
    materials_included = models.TextField(blank=True, verbose_name="Supports inclus")
    equipment_required = models.TextField(blank=True, verbose_name="Équipements requis")

    # Certification
    certification_type = models.CharField(
        max_length=50,
        choices=[
            ("attestation", "Attestation de formation"),
            ("certificat", "Certificat professionnel"),
            ("diplome", "Diplôme"),
            ("aucun", "Aucune certification"),
        ],
        default="attestation",
        verbose_name="Type de certification",
    )
    certification_validity_years = models.PositiveIntegerField(
        default=5, verbose_name="Validité certification (années)"
    )

    # Status and visibility
    is_active = models.BooleanField(default=True, verbose_name="Formation active")
    is_public = models.BooleanField(default=True, verbose_name="Visible publiquement")

    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def sessions_count(self):
        """Count of all sessions for this formation"""
        return self.session_set.count()

    @property
    def active_sessions_count(self):
        """Count of active sessions"""
        return self.session_set.filter(
            status__in=["planifiee", "confirmee", "en_cours"]
        ).count()

    @property
    def total_participants_trained(self):
        """Total participants who completed this formation"""
        from .models import Enrollment

        return Enrollment.objects.filter(
            session__formation=self, status="presente", session__status="terminee"
        ).count()


class TrainingRoom(TimestampedModel):
    """Training facility/room management"""

    name = models.CharField(max_length=100, verbose_name="Nom de la salle")
    location = models.CharField(max_length=200, verbose_name="Localisation")
    capacity = models.PositiveIntegerField(verbose_name="Capacité")

    # Equipment and features
    equipment = models.TextField(blank=True, verbose_name="Équipements disponibles")
    features = models.TextField(blank=True, verbose_name="Caractéristiques")

    # Pricing
    daily_rate = models.DecimalField(
        max_digits=8, decimal_places=2, default=0, verbose_name="Tarif journalier (DA)"
    )
    hourly_rate = models.DecimalField(
        max_digits=8, decimal_places=2, default=0, verbose_name="Tarif horaire (DA)"
    )

    # Status
    is_active = models.BooleanField(default=True, verbose_name="Salle active")
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Salle de Formation"
        verbose_name_plural = "Salles de Formation"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.capacity} places)"

    def is_available(self, start_date, end_date, exclude_session=None):
        """Check if room is available for given date range"""
        sessions = Session.objects.filter(
            room=self,
            start_date__lte=end_date,
            end_date__gte=start_date,
            status__in=["planifiee", "confirmee", "en_cours"],
        )

        if exclude_session:
            sessions = sessions.exclude(id=exclude_session.id)

        return not sessions.exists()


class Session(TimestampedModel):
    """Scheduled instance of a formation"""

    formation = models.ForeignKey(
        Formation, on_delete=models.CASCADE, verbose_name="Formation"
    )
    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence")

    # Scheduling
    start_date = models.DateField(verbose_name="Date de début")
    end_date = models.DateField(verbose_name="Date de fin")
    start_time = models.TimeField(null=True, blank=True, verbose_name="Heure de début")
    end_time = models.TimeField(null=True, blank=True, verbose_name="Heure de fin")

    # Resources
    trainer = models.ForeignKey(
        "resources.Trainer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Formateur",
    )
    room = models.ForeignKey(
        TrainingRoom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Salle",
    )

    # Pricing (can override formation defaults)
    price_per_participant = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix par participant (DA)",
    )
    group_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix forfaitaire (DA)",
    )

    # Status and management
    status = models.CharField(
        max_length=20,
        choices=[
            ("planifiee", "Planifiée"),
            ("confirmee", "Confirmée"),
            ("en_cours", "En cours"),
            ("terminee", "Terminée"),
            ("annulee", "Annulée"),
            ("reportee", "Reportée"),
        ],
        default="planifiee",
        verbose_name="Statut",
    )

    # Additional information
    notes = models.TextField(blank=True, verbose_name="Notes")
    special_requirements = models.TextField(
        blank=True, verbose_name="Exigences particulières"
    )

    class Meta:
        verbose_name = "Session de Formation"
        verbose_name_plural = "Sessions de Formation"
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.reference} - {self.formation.name} ({self.start_date})"

    def save(self, *args, **kwargs):
        if not self.reference:
            from apps.core.utils import generate_next_number

            self.reference = generate_next_number(Session, "reference", "SESS-", 6)

        # Set end_date if not provided
        if not self.end_date and self.start_date:
            from datetime import timedelta

            self.end_date = self.start_date + timedelta(
                days=self.formation.duration_days - 1
            )

        super().save(*args, **kwargs)

    @property
    def enrolled_count(self):
        """Number of enrolled participants"""
        return self.enrollment_set.filter(status__in=["confirmee", "presente"]).count()

    @property
    def present_count(self):
        """Number of participants marked present"""
        return self.enrollment_set.filter(status="presente").count()

    @property
    def capacity_percentage(self):
        """Enrollment percentage of formation max capacity"""
        if self.formation.max_participants > 0:
            return (self.enrolled_count / self.formation.max_participants) * 100
        return 0

    @property
    def effective_price_per_participant(self):
        """Get effective price (session override or formation default)"""
        return self.price_per_participant or self.formation.price_per_participant

    @property
    def effective_group_price(self):
        """Get effective group price"""
        return self.group_price or self.formation.group_price

    @property
    def total_revenue(self):
        """Calculate total revenue for this session"""
        if self.effective_group_price:
            return self.effective_group_price
        else:
            return self.effective_price_per_participant * self.enrolled_count

    def can_be_cancelled(self):
        """Check if session can be cancelled"""
        return self.status in ["planifiee", "confirmee"] and self.enrolled_count == 0

    def can_start(self):
        """Check if session can start"""
        return (
            self.status == "confirmee"
            and self.trainer is not None
            and self.enrolled_count >= self.formation.min_participants
        )


class Enrollment(TimestampedModel):
    """Participant enrollment in a session"""

    session = models.ForeignKey(
        Session, on_delete=models.CASCADE, verbose_name="Session"
    )
    participant = models.ForeignKey(
        "clients.Participant", on_delete=models.CASCADE, verbose_name="Participant"
    )

    # Enrollment details
    enrollment_date = models.DateField(
        auto_now_add=True, verbose_name="Date d'inscription"
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ("en_attente", "En attente"),
            ("confirmee", "Confirmée"),
            ("presente", "Présent(e)"),
            ("absente", "Absent(e)"),
            ("annulee", "Annulée"),
        ],
        default="confirmee",
        verbose_name="Statut",
    )

    # Pricing
    price_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix payé (DA)",
    )

    # Attendance and evaluation
    attendance_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Taux de présence (%)",
    )
    final_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        verbose_name="Note finale (/20)",
    )

    # Certification
    certificate_issued = models.BooleanField(
        default=False, verbose_name="Attestation émise"
    )
    certificate_number = models.CharField(
        max_length=50, blank=True, verbose_name="Numéro d'attestation"
    )
    certificate_date = models.DateField(
        null=True, blank=True, verbose_name="Date d'émission"
    )

    # Additional information
    notes = models.TextField(blank=True, verbose_name="Notes")
    special_needs = models.TextField(blank=True, verbose_name="Besoins particuliers")

    class Meta:
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        unique_together = ["session", "participant"]
        ordering = ["-enrollment_date"]

    def __str__(self):
        return f"{self.participant.get_full_name()} - {self.session.reference}"

    def save(self, *args, **kwargs):
        # Auto-generate certificate number if marked present and passed
        if (
            self.status == "presente"
            and not self.certificate_number
            and self.session.formation.certification_type != "aucun"
        ):
            from apps.core.utils import generate_next_number

            self.certificate_number = generate_next_number(
                Enrollment, "certificate_number", "CERT-", 8
            )
            self.certificate_issued = True
            if not self.certificate_date:
                from django.utils import timezone

                self.certificate_date = timezone.now().date()

        super().save(*args, **kwargs)

    @property
    def passed(self):
        """Check if participant passed the formation"""
        if self.final_score is not None:
            return self.final_score >= 10  # Passing grade is 10/20
        return self.status == "presente"  # Default to present status

    @property
    def can_receive_certificate(self):
        """Check if participant can receive certificate"""
        return (
            self.status == "presente"
            and self.passed
            and self.session.formation.certification_type != "aucun"
        )


class SessionMaterial(TimestampedModel):
    """Materials and resources for a session"""

    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name="materials",
        verbose_name="Session",
    )
    name = models.CharField(max_length=200, verbose_name="Nom du support")
    description = models.TextField(blank=True, verbose_name="Description")
    file = models.FileField(
        upload_to="session_materials/", null=True, blank=True, verbose_name="Fichier"
    )
    url = models.URLField(blank=True, verbose_name="Lien externe")
    is_required = models.BooleanField(default=False, verbose_name="Obligatoire")

    class Meta:
        verbose_name = "Support de Formation"
        verbose_name_plural = "Supports de Formation"

    def __str__(self):
        return f"{self.session.reference} - {self.name}"


class SessionEquipment(TimestampedModel):
    """Equipment assigned to a session"""

    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name="equipment",
        verbose_name="Session",
    )
    equipment = models.ForeignKey(
        "resources.Equipment",
        on_delete=models.CASCADE,
        null=True,
        verbose_name="Équipement",
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name="Quantité")
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Équipement de Session"
        verbose_name_plural = "Équipements de Session"
        unique_together = ["session", "equipment"]

    def __str__(self):
        return f"{self.session.reference} - {self.equipment.name} (x{self.quantity})"
