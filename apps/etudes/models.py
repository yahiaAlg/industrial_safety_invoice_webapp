"""
Models for industrial safety studies and consulting projects
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from apps.core.models import TimestampedModel


class StudyType(models.Model):
    """Types of safety studies offered"""

    name = models.CharField(max_length=100, verbose_name="Nom")
    description = models.TextField(blank=True, verbose_name="Description")
    typical_duration_days = models.PositiveIntegerField(
        verbose_name="Durée typique (jours)"
    )
    base_price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Prix de base (DA)"
    )
    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        verbose_name = "Type d'Étude"
        verbose_name_plural = "Types d'Études"
        ordering = ["name"]

    def __str__(self):
        return self.name


class StudyProject(TimestampedModel):
    """Main project entity for safety studies"""

    title = models.CharField(max_length=200, verbose_name="Titre du projet")
    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence")
    client = models.ForeignKey(
        "clients.Client", on_delete=models.CASCADE, verbose_name="Client"
    )
    study_type = models.ForeignKey(
        StudyType, on_delete=models.SET_NULL, null=True, verbose_name="Type d'étude"
    )

    # Project scope and details
    description = models.TextField(verbose_name="Description du projet")
    objectives = models.TextField(verbose_name="Objectifs")
    scope = models.TextField(verbose_name="Périmètre d'intervention")
    site_location = models.CharField(
        max_length=200, verbose_name="Localisation du site"
    )

    # Timeline
    start_date = models.DateField(verbose_name="Date de début")
    planned_end_date = models.DateField(verbose_name="Date de fin prévue")
    actual_end_date = models.DateField(
        null=True, blank=True, verbose_name="Date de fin réelle"
    )

    # Project management
    project_manager = models.ForeignKey(
        "resources.Engineer",
        on_delete=models.SET_NULL,
        null=True,
        related_name="managed_projects",
        verbose_name="Chef de projet",
    )

    # Financial
    estimated_budget = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Budget estimé (DA)"
    )
    actual_cost = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, verbose_name="Coût réel (DA)"
    )

    # Status and priority
    status = models.CharField(
        max_length=20,
        choices=[
            ("brouillon", "Brouillon"),
            ("en_cours", "En cours"),
            ("en_attente", "En attente client"),
            ("termine", "Terminé"),
            ("annule", "Annulé"),
            ("suspendu", "Suspendu"),
        ],
        default="brouillon",
        verbose_name="Statut",
    )

    priority = models.CharField(
        max_length=10,
        choices=[
            ("basse", "Basse"),
            ("normale", "Normale"),
            ("haute", "Haute"),
            ("urgente", "Urgente"),
        ],
        default="normale",
        verbose_name="Priorité",
    )

    # Additional information
    notes = models.TextField(blank=True, verbose_name="Notes")
    confidentiality_level = models.CharField(
        max_length=20,
        choices=[
            ("public", "Public"),
            ("interne", "Interne"),
            ("confidentiel", "Confidentiel"),
            ("secret", "Secret"),
        ],
        default="interne",
        verbose_name="Niveau de confidentialité",
    )

    class Meta:
        verbose_name = "Projet d'Étude"
        verbose_name_plural = "Projets d'Études"
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.reference} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.reference:
            from apps.core.utils import generate_next_number

            self.reference = generate_next_number(StudyProject, "reference", "ETU-", 6)
        super().save(*args, **kwargs)

    @property
    def progress_percentage(self):
        """Calculate project progress based on completed phases"""
        total_phases = self.phases.count()
        if total_phases == 0:
            return 0
        completed_phases = self.phases.filter(status="termine").count()
        return (completed_phases / total_phases) * 100

    @property
    def days_remaining(self):
        """Days remaining until planned end date"""
        from django.utils import timezone

        if self.planned_end_date:
            today = timezone.now().date()
            return (self.planned_end_date - today).days
        return None

    @property
    def is_overdue(self):
        """Check if project is overdue"""
        from django.utils import timezone

        if self.planned_end_date and self.status not in ["termine", "annule"]:
            return timezone.now().date() > self.planned_end_date
        return False

    @property
    def total_invoiced(self):
        """Total amount invoiced for this project"""
        from apps.financial.models import Invoice

        return Invoice.objects.filter(etude_project=self).aggregate(
            total=models.Sum("total_amount")
        )["total"] or Decimal("0.00")

    @property
    def margin(self):
        """Project margin (invoiced - actual cost)"""
        return self.total_invoiced - self.actual_cost


class ProjectPhase(TimestampedModel):
    """Phases within a study project"""

    project = models.ForeignKey(
        StudyProject,
        on_delete=models.CASCADE,
        related_name="phases",
        verbose_name="Projet",
    )
    name = models.CharField(max_length=100, verbose_name="Nom de la phase")
    description = models.TextField(verbose_name="Description")
    order = models.PositiveIntegerField(verbose_name="Ordre")

    # Timeline
    planned_start_date = models.DateField(verbose_name="Date de début prévue")
    planned_end_date = models.DateField(verbose_name="Date de fin prévue")
    actual_start_date = models.DateField(
        null=True, blank=True, verbose_name="Date de début réelle"
    )
    actual_end_date = models.DateField(
        null=True, blank=True, verbose_name="Date de fin réelle"
    )

    # Resources
    assigned_engineer = models.ForeignKey(
        "resources.Engineer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Ingénieur assigné",
    )
    estimated_hours = models.DecimalField(
        max_digits=6, decimal_places=1, verbose_name="Heures estimées"
    )
    actual_hours = models.DecimalField(
        max_digits=6, decimal_places=1, default=0, verbose_name="Heures réelles"
    )

    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ("planifiee", "Planifiée"),
            ("en_cours", "En cours"),
            ("en_attente", "En attente"),
            ("termine", "Terminée"),
            ("annulee", "Annulée"),
        ],
        default="planifiee",
        verbose_name="Statut",
    )

    # Deliverables and invoicing
    deliverables_required = models.TextField(verbose_name="Livrables requis")
    is_billable = models.BooleanField(default=True, verbose_name="Facturable")
    invoice_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Montant à facturer (DA)",
    )

    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Phase de Projet"
        verbose_name_plural = "Phases de Projet"
        ordering = ["project", "order"]
        unique_together = ["project", "order"]

    def __str__(self):
        return f"{self.project.reference} - Phase {self.order}: {self.name}"

    @property
    def duration_planned(self):
        """Planned duration in days"""
        if self.planned_start_date and self.planned_end_date:
            return (self.planned_end_date - self.planned_start_date).days + 1
        return 0

    @property
    def duration_actual(self):
        """Actual duration in days"""
        if self.actual_start_date and self.actual_end_date:
            return (self.actual_end_date - self.actual_start_date).days + 1
        return 0

    @property
    def progress_percentage(self):
        """Phase progress based on deliverables completion"""
        total_deliverables = self.deliverables.count()
        if total_deliverables == 0:
            return 100 if self.status == "termine" else 0
        completed_deliverables = self.deliverables.filter(status="approuve").count()
        return (completed_deliverables / total_deliverables) * 100

    def can_start(self):
        """Check if phase can be started"""
        return self.status == "planifiee" and self.assigned_engineer is not None

    def can_complete(self):
        """Check if phase can be completed"""
        return (
            self.status == "en_cours"
            and self.deliverables.filter(
                status__in=["brouillon", "en_revision"]
            ).count()
            == 0
        )


class Deliverable(TimestampedModel):
    """Deliverable documents for project phases"""

    phase = models.ForeignKey(
        ProjectPhase,
        on_delete=models.CASCADE,
        related_name="deliverables",
        verbose_name="Phase",
    )
    name = models.CharField(max_length=200, verbose_name="Nom du livrable")
    description = models.TextField(verbose_name="Description")
    type = models.CharField(
        max_length=50,
        choices=[
            ("rapport", "Rapport"),
            ("plan", "Plan/Schéma"),
            ("procedure", "Procédure"),
            ("analyse", "Analyse de risques"),
            ("audit", "Rapport d'audit"),
            ("formation", "Support de formation"),
            ("autre", "Autre"),
        ],
        verbose_name="Type",
    )

    # File management
    file = models.FileField(
        upload_to="deliverables/", null=True, blank=True, verbose_name="Fichier"
    )
    version = models.CharField(max_length=10, default="1.0", verbose_name="Version")

    # Status and approval
    status = models.CharField(
        max_length=20,
        choices=[
            ("brouillon", "Brouillon"),
            ("en_revision", "En révision"),
            ("approuve", "Approuvé"),
            ("rejete", "Rejeté"),
        ],
        default="brouillon",
        verbose_name="Statut",
    )

    # Dates
    due_date = models.DateField(verbose_name="Date d'échéance")
    submitted_date = models.DateField(
        null=True, blank=True, verbose_name="Date de soumission"
    )
    approved_date = models.DateField(
        null=True, blank=True, verbose_name="Date d'approbation"
    )

    # Review information
    reviewer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_deliverables",
        verbose_name="Réviseur",
    )
    review_comments = models.TextField(
        blank=True, verbose_name="Commentaires de révision"
    )

    class Meta:
        verbose_name = "Livrable"
        verbose_name_plural = "Livrables"
        ordering = ["phase", "due_date"]

    def __str__(self):
        return f"{self.phase.project.reference} - {self.name} v{self.version}"

    @property
    def is_overdue(self):
        """Check if deliverable is overdue"""
        from django.utils import timezone

        if self.due_date and self.status not in ["approuve"]:
            return timezone.now().date() > self.due_date
        return False

    def submit(self):
        """Submit deliverable for review"""
        if self.status == "brouillon":
            self.status = "en_revision"
            if not self.submitted_date:
                from django.utils import timezone

                self.submitted_date = timezone.now().date()
            self.save()

    def approve(self, reviewer=None):
        """Approve deliverable"""
        if self.status == "en_revision":
            self.status = "approuve"
            self.reviewer = reviewer
            from django.utils import timezone

            self.approved_date = timezone.now().date()
            self.save()

    def reject(self, reviewer=None, comments=""):
        """Reject deliverable"""
        if self.status == "en_revision":
            self.status = "rejete"
            self.reviewer = reviewer
            self.review_comments = comments
            self.save()


class ProjectExpense(TimestampedModel):
    """Expenses specific to a project"""

    project = models.ForeignKey(
        StudyProject,
        on_delete=models.CASCADE,
        related_name="expenses",
        verbose_name="Projet",
    )
    phase = models.ForeignKey(
        ProjectPhase,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Phase",
    )

    description = models.CharField(max_length=200, verbose_name="Description")
    category = models.CharField(
        max_length=50,
        choices=[
            ("transport", "Transport"),
            ("hebergement", "Hébergement"),
            ("materiel", "Matériel"),
            ("sous_traitance", "Sous-traitance"),
            ("formation", "Formation"),
            ("autre", "Autre"),
        ],
        verbose_name="Catégorie",
    )

    amount = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Montant (DA)"
    )
    expense_date = models.DateField(verbose_name="Date de dépense")

    # Documentation
    receipt = models.FileField(
        upload_to="project_expenses/",
        null=True,
        blank=True,
        verbose_name="Justificatif",
    )
    notes = models.TextField(blank=True, verbose_name="Notes")

    # Approval
    is_approved = models.BooleanField(default=False, verbose_name="Approuvé")
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Approuvé par",
    )
    approved_date = models.DateField(
        null=True, blank=True, verbose_name="Date d'approbation"
    )

    class Meta:
        verbose_name = "Dépense Projet"
        verbose_name_plural = "Dépenses Projet"
        ordering = ["-expense_date"]

    def __str__(self):
        return f"{self.project.reference} - {self.description} ({self.amount} DA)"


class ProjectTeam(TimestampedModel):
    """Team members assigned to a project"""

    project = models.ForeignKey(
        StudyProject,
        on_delete=models.CASCADE,
        related_name="team_members",
        verbose_name="Projet",
    )
    engineer = models.ForeignKey(
        "resources.Engineer", on_delete=models.CASCADE, verbose_name="Ingénieur"
    )
    role = models.CharField(
        max_length=50,
        choices=[
            ("chef_projet", "Chef de projet"),
            ("ingenieur_senior", "Ingénieur senior"),
            ("ingenieur_junior", "Ingénieur junior"),
            ("consultant", "Consultant"),
            ("technicien", "Technicien"),
        ],
        verbose_name="Rôle",
    )

    start_date = models.DateField(verbose_name="Date de début")
    end_date = models.DateField(null=True, blank=True, verbose_name="Date de fin")
    allocation_percentage = models.PositiveIntegerField(
        default=100,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name="Allocation (%)",
    )

    is_active = models.BooleanField(default=True, verbose_name="Actif")
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Membre d'Équipe"
        verbose_name_plural = "Membres d'Équipe"
        unique_together = ["project", "engineer"]

    def __str__(self):
        return f"{self.project.reference} - {self.engineer} ({self.role})"


class ProjectMilestone(TimestampedModel):
    """Important milestones in project timeline"""

    project = models.ForeignKey(
        StudyProject,
        on_delete=models.CASCADE,
        related_name="milestones",
        verbose_name="Projet",
    )
    name = models.CharField(max_length=100, verbose_name="Nom du jalon")
    description = models.TextField(verbose_name="Description")
    planned_date = models.DateField(verbose_name="Date prévue")
    actual_date = models.DateField(null=True, blank=True, verbose_name="Date réelle")

    is_critical = models.BooleanField(default=False, verbose_name="Critique")
    is_completed = models.BooleanField(default=False, verbose_name="Terminé")

    class Meta:
        verbose_name = "Jalon de Projet"
        verbose_name_plural = "Jalons de Projet"
        ordering = ["project", "planned_date"]

    def __str__(self):
        return f"{self.project.reference} - {self.name}"

    @property
    def is_overdue(self):
        """Check if milestone is overdue"""
        from django.utils import timezone

        if not self.is_completed and self.planned_date:
            return timezone.now().date() > self.planned_date
        return False
