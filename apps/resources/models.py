"""
Models for resource management (trainers, engineers, equipment)
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.core.models import TimestampedModel


class Trainer(TimestampedModel):
    """Trainer/Formateur resource management"""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="trainer_profile",
        verbose_name="Utilisateur",
    )

    # Professional information
    employee_id = models.CharField(
        max_length=20, unique=True, null=True, verbose_name="N° Employé"
    )
    specializations = models.TextField(verbose_name="Spécialisations")
    certifications = models.TextField(blank=True, verbose_name="Certifications")
    experience_years = models.PositiveIntegerField(verbose_name="Années d'expérience")

    # Contact information
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    mobile = models.CharField(max_length=20, verbose_name="Mobile")
    emergency_contact = models.CharField(
        max_length=100, blank=True, verbose_name="Contact d'urgence"
    )
    emergency_phone = models.CharField(
        max_length=20, blank=True, verbose_name="Téléphone d'urgence"
    )

    # Professional details
    hourly_rate = models.DecimalField(
        max_digits=8, decimal_places=2, verbose_name="Tarif horaire (DA)"
    )
    daily_rate = models.DecimalField(
        max_digits=8, decimal_places=2, verbose_name="Tarif journalier (DA)"
    )

    # Availability and status
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    is_external = models.BooleanField(default=False, verbose_name="Formateur externe")
    max_sessions_per_month = models.PositiveIntegerField(
        default=20, verbose_name="Sessions max/mois"
    )

    # Additional information
    bio = models.TextField(blank=True, verbose_name="Biographie")
    photo = models.ImageField(
        upload_to="trainers/", null=True, blank=True, verbose_name="Photo"
    )
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Formateur"
        verbose_name_plural = "Formateurs"
        ordering = ["user__last_name", "user__first_name"]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.employee_id}"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def current_month_sessions(self):
        """Count of sessions this month"""
        from django.utils import timezone
        from apps.formations.models import Session

        today = timezone.now().date()
        first_day = today.replace(day=1)

        return Session.objects.filter(
            trainer=self,
            start_date__gte=first_day,
            start_date__lte=today,
            status__in=["confirmee", "en_cours", "terminee"],
        ).count()

    @property
    def availability_percentage(self):
        """Current availability percentage"""
        current_sessions = self.current_month_sessions
        if self.max_sessions_per_month > 0:
            return max(0, 100 - (current_sessions / self.max_sessions_per_month * 100))
        return 0

    def is_available_on_date(self, date):
        """Check if trainer is available on specific date"""
        from apps.formations.models import Session

        conflicting_sessions = Session.objects.filter(
            trainer=self,
            start_date__lte=date,
            end_date__gte=date,
            status__in=["confirmee", "en_cours"],
        )

        return not conflicting_sessions.exists()


class Engineer(TimestampedModel):
    """Engineer/Ingénieur resource management"""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="engineer_profile",
        verbose_name="Utilisateur",
    )

    # Professional information
    employee_id = models.CharField(
        max_length=20, unique=True, null=True, verbose_name="N° Employé"
    )
    specializations = models.TextField(verbose_name="Spécialisations")
    certifications = models.TextField(blank=True, verbose_name="Certifications")
    experience_years = models.PositiveIntegerField(verbose_name="Années d'expérience")

    # Engineering specific
    engineering_degree = models.CharField(
        max_length=100, verbose_name="Diplôme d'ingénieur"
    )
    professional_license = models.CharField(
        max_length=50, blank=True, verbose_name="Licence professionnelle"
    )

    # Contact information
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    mobile = models.CharField(max_length=20, verbose_name="Mobile")
    emergency_contact = models.CharField(
        max_length=100, blank=True, verbose_name="Contact d'urgence"
    )
    emergency_phone = models.CharField(
        max_length=20, blank=True, verbose_name="Téléphone d'urgence"
    )

    # Professional details
    hourly_rate = models.DecimalField(
        max_digits=8, decimal_places=2, verbose_name="Tarif horaire (DA)"
    )
    daily_rate = models.DecimalField(
        max_digits=8, decimal_places=2, verbose_name="Tarif journalier (DA)"
    )

    # Availability and status
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    is_external = models.BooleanField(default=False, verbose_name="Ingénieur externe")
    max_projects = models.PositiveIntegerField(
        default=5, verbose_name="Projets max simultanés"
    )

    # Additional information
    bio = models.TextField(blank=True, verbose_name="Biographie")
    photo = models.ImageField(
        upload_to="engineers/", null=True, blank=True, verbose_name="Photo"
    )
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Ingénieur"
        verbose_name_plural = "Ingénieurs"
        ordering = ["user__last_name", "user__first_name"]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.employee_id}"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def active_projects_count(self):
        """Count of active projects"""
        from apps.etudes.models import ProjectTeam

        return ProjectTeam.objects.filter(
            engineer=self, is_active=True, project__status="en_cours"
        ).count()

    @property
    def workload_percentage(self):
        """Current workload percentage"""
        active_projects = self.active_projects_count
        if self.max_projects > 0:
            return min(100, (active_projects / self.max_projects * 100))
        return 0

    @property
    def is_overloaded(self):
        """Check if engineer is overloaded"""
        return self.active_projects_count > self.max_projects


class Equipment(TimestampedModel):
    """Equipment and tools management"""

    name = models.CharField(max_length=100, verbose_name="Nom")
    equipment_type = models.CharField(
        max_length=50,
        choices=[
            ("formation", "Matériel de formation"),
            ("securite", "Équipement de sécurité"),
            ("mesure", "Instrument de mesure"),
            ("informatique", "Matériel informatique"),
            ("audiovisuel", "Matériel audiovisuel"),
            ("autre", "Autre"),
        ],
        verbose_name="Type d'équipement",
    )

    # Identification
    serial_number = models.CharField(
        max_length=50, unique=True, verbose_name="Numéro de série"
    )
    model = models.CharField(max_length=100, blank=True, verbose_name="Modèle")
    manufacturer = models.CharField(
        max_length=100, blank=True, verbose_name="Fabricant"
    )

    # Specifications
    description = models.TextField(verbose_name="Description")
    specifications = models.TextField(
        blank=True, verbose_name="Spécifications techniques"
    )

    # Financial information
    purchase_date = models.DateField(null=True, blank=True, verbose_name="Date d'achat")
    purchase_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Prix d'achat (DA)",
    )
    current_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Valeur actuelle (DA)",
    )

    # Status and location
    status = models.CharField(
        max_length=20,
        choices=[
            ("disponible", "Disponible"),
            ("en_cours", "En cours d'utilisation"),
            ("maintenance", "En maintenance"),
            ("hors_service", "Hors service"),
            ("reforme", "Réformé"),
        ],
        default="disponible",
        verbose_name="Statut",
    )

    location = models.CharField(max_length=100, blank=True, verbose_name="Localisation")
    responsible_person = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Responsable",
    )

    # Maintenance
    last_maintenance_date = models.DateField(
        null=True, blank=True, verbose_name="Dernière maintenance"
    )
    next_maintenance_date = models.DateField(
        null=True, blank=True, verbose_name="Prochaine maintenance"
    )
    maintenance_notes = models.TextField(
        blank=True, verbose_name="Notes de maintenance"
    )

    # Additional information
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Équipement"
        verbose_name_plural = "Équipements"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.serial_number}"

    @property
    def is_available(self):
        """Check if equipment is available for use"""
        return self.status == "disponible" and self.is_active

    @property
    def needs_maintenance(self):
        """Check if equipment needs maintenance"""
        if self.next_maintenance_date:
            from django.utils import timezone

            return timezone.now().date() >= self.next_maintenance_date
        return False


class EquipmentMaintenance(TimestampedModel):
    """Equipment maintenance history"""

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.CASCADE,
        related_name="maintenance_history",
        verbose_name="Équipement",
    )
    maintenance_type = models.CharField(
        max_length=20,
        choices=[
            ("preventive", "Préventive"),
            ("corrective", "Corrective"),
            ("calibration", "Étalonnage"),
            ("reparation", "Réparation"),
        ],
        verbose_name="Type de maintenance",
    )

    # Maintenance details
    maintenance_date = models.DateField(verbose_name="Date de maintenance")
    performed_by = models.CharField(max_length=100, verbose_name="Effectuée par")
    description = models.TextField(verbose_name="Description des travaux")
    cost = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True, verbose_name="Coût (DA)"
    )

    # Parts and materials
    parts_replaced = models.TextField(blank=True, verbose_name="Pièces remplacées")
    supplier = models.CharField(max_length=100, blank=True, verbose_name="Fournisseur")

    # Next maintenance
    next_maintenance_date = models.DateField(
        null=True, blank=True, verbose_name="Prochaine maintenance"
    )

    # Documentation
    receipt = models.FileField(
        upload_to="maintenance/", null=True, blank=True, verbose_name="Facture/Reçu"
    )
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Maintenance Équipement"
        verbose_name_plural = "Maintenances Équipement"
        ordering = ["-maintenance_date"]

    def __str__(self):
        return f"{self.equipment.name} - {self.get_maintenance_type_display()} - {self.maintenance_date}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Update equipment maintenance dates
        if self.next_maintenance_date:
            self.equipment.next_maintenance_date = self.next_maintenance_date
        self.equipment.last_maintenance_date = self.maintenance_date
        self.equipment.save()


class ResourceAllocation(TimestampedModel):
    """Track resource allocation across formations and études"""

    # Resource type
    resource_type = models.CharField(
        max_length=20,
        choices=[
            ("trainer", "Formateur"),
            ("engineer", "Ingénieur"),
            ("equipment", "Équipement"),
        ],
        verbose_name="Type de ressource",
    )

    # Resource references
    trainer = models.ForeignKey(
        Trainer,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Formateur",
    )
    engineer = models.ForeignKey(
        Engineer,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Ingénieur",
    )
    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Équipement",
    )

    # Allocation details
    start_date = models.DateField(verbose_name="Date de début")
    end_date = models.DateField(verbose_name="Date de fin")
    allocation_percentage = models.PositiveIntegerField(
        default=100,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name="Allocation (%)",
    )

    # Service references
    formation_session = models.ForeignKey(
        "formations.Session",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Session de formation",
    )
    etude_project = models.ForeignKey(
        "etudes.StudyProject",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Projet d'étude",
    )

    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ("planifiee", "Planifiée"),
            ("confirmee", "Confirmée"),
            ("en_cours", "En cours"),
            ("terminee", "Terminée"),
            ("annulee", "Annulée"),
        ],
        default="planifiee",
        verbose_name="Statut",
    )

    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Allocation de Ressource"
        verbose_name_plural = "Allocations de Ressources"
        ordering = ["-start_date"]

    def __str__(self):
        resource_name = ""
        if self.trainer:
            resource_name = str(self.trainer)
        elif self.engineer:
            resource_name = str(self.engineer)
        elif self.equipment:
            resource_name = str(self.equipment)

        service_name = ""
        if self.formation_session:
            service_name = str(self.formation_session)
        elif self.etude_project:
            service_name = str(self.etude_project)

        return f"{resource_name} → {service_name} ({self.start_date})"

    def clean(self):
        from django.core.exceptions import ValidationError

        # Ensure exactly one resource is selected
        resources = [self.trainer, self.engineer, self.equipment]
        selected_resources = [r for r in resources if r is not None]

        if len(selected_resources) != 1:
            raise ValidationError("Exactement une ressource doit être sélectionnée.")

        # Ensure exactly one service is selected
        services = [self.formation_session, self.etude_project]
        selected_services = [s for s in services if s is not None]

        if len(selected_services) != 1:
            raise ValidationError("Exactement un service doit être sélectionné.")

        # Set resource_type based on selected resource
        if self.trainer:
            self.resource_type = "trainer"
        elif self.engineer:
            self.resource_type = "engineer"
        elif self.equipment:
            self.resource_type = "equipment"

    @property
    def resource_name(self):
        """Get the name of the allocated resource"""
        if self.trainer:
            return str(self.trainer)
        elif self.engineer:
            return str(self.engineer)
        elif self.equipment:
            return str(self.equipment)
        return "N/A"

    @property
    def service_name(self):
        """Get the name of the service"""
        if self.formation_session:
            return str(self.formation_session)
        elif self.etude_project:
            return str(self.etude_project)
        return "N/A"
