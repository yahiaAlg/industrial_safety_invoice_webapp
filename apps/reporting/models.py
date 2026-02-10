"""
Models for reporting and analytics
"""

from django.db import models
from django.contrib.auth.models import User
from apps.core.models import TimestampedModel


class ReportTemplate(TimestampedModel):
    """Predefined report templates"""

    name = models.CharField(max_length=100, verbose_name="Nom du rapport")
    description = models.TextField(verbose_name="Description")
    report_type = models.CharField(
        max_length=50,
        choices=[
            ("financial", "Financier"),
            ("operational", "Opérationnel"),
            ("resource", "Ressources"),
            ("client", "Clients"),
            ("formation", "Formations"),
            ("etude", "Études"),
        ],
        verbose_name="Type de rapport",
    )

    # Report configuration
    data_sources = models.JSONField(default=dict, verbose_name="Sources de données")
    filters = models.JSONField(default=dict, verbose_name="Filtres")
    grouping = models.JSONField(default=dict, verbose_name="Regroupement")
    calculations = models.JSONField(default=dict, verbose_name="Calculs")

    # Access control
    is_public = models.BooleanField(default=False, verbose_name="Public")
    allowed_roles = models.JSONField(default=list, verbose_name="Rôles autorisés")

    # Scheduling
    is_scheduled = models.BooleanField(default=False, verbose_name="Planifié")
    schedule_frequency = models.CharField(
        max_length=20,
        choices=[
            ("daily", "Quotidien"),
            ("weekly", "Hebdomadaire"),
            ("monthly", "Mensuel"),
            ("quarterly", "Trimestriel"),
        ],
        blank=True,
        verbose_name="Fréquence",
    )

    created_by = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="Créé par"
    )
    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        verbose_name = "Modèle de Rapport"
        verbose_name_plural = "Modèles de Rapport"
        ordering = ["name"]

    def __str__(self):
        return self.name


class ReportExecution(TimestampedModel):
    """Track report executions"""

    template = models.ForeignKey(
        ReportTemplate, on_delete=models.CASCADE, verbose_name="Modèle"
    )
    executed_by = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="Exécuté par"
    )

    # Execution details
    start_time = models.DateTimeField(verbose_name="Heure de début")
    end_time = models.DateTimeField(null=True, blank=True, verbose_name="Heure de fin")
    status = models.CharField(
        max_length=20,
        choices=[
            ("running", "En cours"),
            ("completed", "Terminé"),
            ("failed", "Échoué"),
            ("cancelled", "Annulé"),
        ],
        default="running",
        verbose_name="Statut",
    )

    # Parameters used
    parameters = models.JSONField(default=dict, verbose_name="Paramètres")

    # Results
    result_data = models.JSONField(default=dict, verbose_name="Données résultat")
    error_message = models.TextField(blank=True, verbose_name="Message d'erreur")

    # Output
    output_format = models.CharField(
        max_length=20,
        choices=[("html", "HTML"), ("pdf", "PDF"), ("excel", "Excel"), ("csv", "CSV")],
        default="html",
        verbose_name="Format de sortie",
    )
    output_file = models.FileField(
        upload_to="reports/", null=True, blank=True, verbose_name="Fichier de sortie"
    )

    class Meta:
        verbose_name = "Exécution de Rapport"
        verbose_name_plural = "Exécutions de Rapport"
        ordering = ["-start_time"]

    def __str__(self):
        return f"{self.template.name} - {self.start_time}"

    @property
    def duration(self):
        """Calculate execution duration"""
        if self.end_time:
            return self.end_time - self.start_time
        return None


class Dashboard(TimestampedModel):
    """Custom dashboards"""

    name = models.CharField(max_length=100, verbose_name="Nom du tableau de bord")
    description = models.TextField(blank=True, verbose_name="Description")

    # Dashboard configuration
    layout = models.JSONField(default=dict, verbose_name="Disposition")
    widgets = models.JSONField(default=list, verbose_name="Widgets")

    # Access control
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="Propriétaire"
    )
    is_shared = models.BooleanField(default=False, verbose_name="Partagé")
    shared_with_roles = models.JSONField(
        default=list, verbose_name="Partagé avec les rôles"
    )

    # Settings
    auto_refresh = models.BooleanField(
        default=False, verbose_name="Actualisation automatique"
    )
    refresh_interval = models.PositiveIntegerField(
        default=300, verbose_name="Intervalle d'actualisation (secondes)"
    )

    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        verbose_name = "Tableau de Bord"
        verbose_name_plural = "Tableaux de Bord"
        ordering = ["name"]

    def __str__(self):
        return self.name


class KPIDefinition(TimestampedModel):
    """Key Performance Indicator definitions"""

    name = models.CharField(max_length=100, verbose_name="Nom du KPI")
    description = models.TextField(verbose_name="Description")
    category = models.CharField(
        max_length=50,
        choices=[
            ("financial", "Financier"),
            ("operational", "Opérationnel"),
            ("quality", "Qualité"),
            ("customer", "Client"),
            ("resource", "Ressource"),
        ],
        verbose_name="Catégorie",
    )

    # Calculation
    calculation_method = models.TextField(verbose_name="Méthode de calcul")
    data_sources = models.JSONField(default=list, verbose_name="Sources de données")
    formula = models.TextField(blank=True, verbose_name="Formule")

    # Display
    unit = models.CharField(max_length=20, blank=True, verbose_name="Unité")
    format_type = models.CharField(
        max_length=20,
        choices=[
            ("number", "Nombre"),
            ("percentage", "Pourcentage"),
            ("currency", "Devise"),
            ("duration", "Durée"),
        ],
        default="number",
        verbose_name="Type de format",
    )

    # Targets
    target_value = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Valeur cible",
    )
    warning_threshold = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Seuil d'alerte",
    )
    critical_threshold = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Seuil critique",
    )

    # Settings
    update_frequency = models.CharField(
        max_length=20,
        choices=[
            ("realtime", "Temps réel"),
            ("hourly", "Horaire"),
            ("daily", "Quotidien"),
            ("weekly", "Hebdomadaire"),
            ("monthly", "Mensuel"),
        ],
        default="daily",
        verbose_name="Fréquence de mise à jour",
    )

    is_active = models.BooleanField(default=True, verbose_name="Actif")
    created_by = models.ForeignKey(
        User, on_delete=models.CASCADE, verbose_name="Créé par"
    )

    class Meta:
        verbose_name = "Définition KPI"
        verbose_name_plural = "Définitions KPI"
        ordering = ["category", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class KPIValue(TimestampedModel):
    """Historical KPI values"""

    kpi = models.ForeignKey(
        KPIDefinition,
        on_delete=models.CASCADE,
        related_name="values",
        verbose_name="KPI",
    )
    value = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="Valeur")
    period_start = models.DateTimeField(verbose_name="Début de période")
    period_end = models.DateTimeField(verbose_name="Fin de période")

    # Context
    context = models.JSONField(default=dict, verbose_name="Contexte")

    # Status based on thresholds
    status = models.CharField(
        max_length=20,
        choices=[
            ("good", "Bon"),
            ("warning", "Alerte"),
            ("critical", "Critique"),
            ("unknown", "Inconnu"),
        ],
        default="unknown",
        verbose_name="Statut",
    )

    class Meta:
        verbose_name = "Valeur KPI"
        verbose_name_plural = "Valeurs KPI"
        ordering = ["-period_end"]
        unique_together = ["kpi", "period_start", "period_end"]

    def __str__(self):
        return f"{self.kpi.name}: {self.value} ({self.period_end.date()})"

    def save(self, *args, **kwargs):
        # Determine status based on thresholds
        if self.kpi.critical_threshold is not None:
            if self.value <= self.kpi.critical_threshold:
                self.status = "critical"
            elif (
                self.kpi.warning_threshold is not None
                and self.value <= self.kpi.warning_threshold
            ):
                self.status = "warning"
            else:
                self.status = "good"
        elif self.kpi.warning_threshold is not None:
            if self.value <= self.kpi.warning_threshold:
                self.status = "warning"
            else:
                self.status = "good"
        else:
            self.status = "unknown"

        super().save(*args, **kwargs)
