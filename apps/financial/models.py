"""
Financial management models for invoicing, payments, and expenses
"""

from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
from apps.core.models import TimestampedModel


class Quote(TimestampedModel):
    """Devis/Quote management for both formations and études"""

    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence")
    client = models.ForeignKey(
        "clients.Client", on_delete=models.CASCADE, verbose_name="Client"
    )

    # Quote type and linking
    quote_type = models.CharField(
        max_length=20,
        choices=[("formation", "Formation"), ("etude", "Étude"), ("mixte", "Mixte")],
        verbose_name="Type de devis",
    )

    # Optional links to specific services
    formation_session = models.ForeignKey(
        "formations.Session",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Session de formation",
    )
    etude_project = models.ForeignKey(
        "etudes.StudyProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Projet d'étude",
    )

    # Quote details
    title = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")

    # Financial information
    subtotal = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Sous-total (DA)"
    )
    tax_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=19.00, verbose_name="Taux TVA (%)"
    )
    tax_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Montant TVA (DA)"
    )
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Montant total (DA)"
    )

    # Validity and status
    valid_until = models.DateField(verbose_name="Valide jusqu'au")
    status = models.CharField(
        max_length=20,
        choices=[
            ("brouillon", "Brouillon"),
            ("envoye", "Envoyé"),
            ("accepte", "Accepté"),
            ("refuse", "Refusé"),
            ("expire", "Expiré"),
        ],
        default="brouillon",
        verbose_name="Statut",
    )

    # Dates
    quote_date = models.DateField(auto_now_add=True, verbose_name="Date du devis")
    sent_date = models.DateField(null=True, blank=True, verbose_name="Date d'envoi")
    response_date = models.DateField(
        null=True, blank=True, verbose_name="Date de réponse"
    )

    # Additional information
    terms_conditions = models.TextField(blank=True, verbose_name="Conditions générales")
    notes = models.TextField(blank=True, verbose_name="Notes internes")

    class Meta:
        verbose_name = "Devis"
        verbose_name_plural = "Devis"
        ordering = ["-quote_date"]

    def __str__(self):
        return f"{self.reference} - {self.client.name}"

    def save(self, *args, **kwargs):
        if not self.reference:
            from apps.core.utils import generate_next_number

            prefix = "DEV-"
            self.reference = generate_next_number(Quote, "reference", prefix, 6)

        # Calculate tax amount and total
        self.tax_amount = self.subtotal * (self.tax_rate / 100)
        self.total_amount = self.subtotal + self.tax_amount

        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        """Check if quote is expired"""
        from django.utils import timezone

        return timezone.now().date() > self.valid_until and self.status not in [
            "accepte",
            "refuse",
        ]

    def can_be_accepted(self):
        """Check if quote can be accepted"""
        return self.status == "envoye" and not self.is_expired


class QuoteItem(TimestampedModel):
    """Individual items within a quote"""

    quote = models.ForeignKey(
        Quote, on_delete=models.CASCADE, related_name="items", verbose_name="Devis"
    )
    description = models.CharField(max_length=200, verbose_name="Description")
    quantity = models.DecimalField(
        max_digits=8, decimal_places=2, default=1, verbose_name="Quantité"
    )
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Prix unitaire (DA)"
    )
    total_price = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Prix total (DA)"
    )

    class Meta:
        verbose_name = "Ligne de Devis"
        verbose_name_plural = "Lignes de Devis"

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quote.reference} - {self.description}"


class Invoice(TimestampedModel):
    """Invoice management for both formations and études"""

    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence")
    client = models.ForeignKey(
        "clients.Client", on_delete=models.CASCADE, verbose_name="Client"
    )

    # Invoice type and linking
    invoice_type = models.CharField(
        max_length=20,
        choices=[("formation", "Formation"), ("etude", "Étude"), ("mixte", "Mixte")],
        verbose_name="Type de facture",
    )

    # Optional links to specific services
    formation_session = models.ForeignKey(
        "formations.Session",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Session de formation",
    )
    etude_project = models.ForeignKey(
        "etudes.StudyProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Projet d'étude",
    )
    quote = models.ForeignKey(
        Quote,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Devis associé",
    )

    # Financial information
    subtotal = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Sous-total (DA)"
    )
    tax_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=19.00, verbose_name="Taux TVA (%)"
    )
    tax_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Montant TVA (DA)"
    )
    total_amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Montant total (DA)"
    )

    # Payment tracking
    amount_paid = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, verbose_name="Montant payé (DA)"
    )

    # Dates
    date_issued = models.DateField(auto_now_add=True, verbose_name="Date d'émission")
    due_date = models.DateField(verbose_name="Date d'échéance")

    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ("brouillon", "Brouillon"),
            ("emise", "Émise"),
            ("partiellement_payee", "Partiellement payée"),
            ("payee", "Payée"),
            ("impayee", "Impayée"),
            ("annulee", "Annulée"),
        ],
        default="brouillon",
        verbose_name="Statut",
    )

    # Additional information
    payment_terms = models.CharField(
        max_length=100, default="30 jours", verbose_name="Conditions de paiement"
    )
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Facture"
        verbose_name_plural = "Factures"
        ordering = ["-date_issued"]

    def __str__(self):
        return f"{self.reference} - {self.client.name}"

    def save(self, *args, **kwargs):
        if not self.reference:
            from apps.core.utils import generate_next_number

            if self.invoice_type == "formation":
                prefix = "FORM-"
            elif self.invoice_type == "etude":
                prefix = "ETU-"
            else:
                prefix = "FACT-"
            self.reference = generate_next_number(Invoice, "reference", prefix, 6)

        # Calculate tax amount and total
        self.tax_amount = self.subtotal * (self.tax_rate / 100)
        self.total_amount = self.subtotal + self.tax_amount

        # Update status based on payment
        if self.amount_paid >= self.total_amount:
            self.status = "payee"
        elif self.amount_paid > 0:
            self.status = "partiellement_payee"
        elif self.status not in ["brouillon", "annulee"]:
            from django.utils import timezone

            if timezone.now().date() > self.due_date:
                self.status = "impayee"
            else:
                self.status = "emise"

        super().save(*args, **kwargs)

    @property
    def outstanding_amount(self):
        """Amount still owed"""
        return self.total_amount - self.amount_paid

    @property
    def is_overdue(self):
        """Check if invoice is overdue"""
        from django.utils import timezone

        return timezone.now().date() > self.due_date and self.status in [
            "emise",
            "partiellement_payee",
            "impayee",
        ]

    @property
    def days_overdue(self):
        """Number of days overdue"""
        if not self.is_overdue:
            return 0
        from django.utils import timezone

        return (timezone.now().date() - self.due_date).days


class InvoiceItem(TimestampedModel):
    """Individual items within an invoice"""

    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="items", verbose_name="Facture"
    )
    description = models.CharField(max_length=200, verbose_name="Description")
    quantity = models.DecimalField(
        max_digits=8, decimal_places=2, default=1, verbose_name="Quantité"
    )
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Prix unitaire (DA)"
    )
    total_price = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Prix total (DA)"
    )

    class Meta:
        verbose_name = "Ligne de Facture"
        verbose_name_plural = "Lignes de Facture"

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice.reference} - {self.description}"


class Payment(TimestampedModel):
    """Payment tracking for invoices"""

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name="Facture",
    )
    reference = models.CharField(max_length=50, verbose_name="Référence paiement")
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Montant (DA)"
    )
    payment_date = models.DateField(verbose_name="Date de paiement")

    payment_method = models.CharField(
        max_length=20,
        choices=[
            ("especes", "Espèces"),
            ("cheque", "Chèque"),
            ("virement", "Virement bancaire"),
            ("carte", "Carte bancaire"),
            ("autre", "Autre"),
        ],
        verbose_name="Mode de paiement",
    )

    # Payment details
    bank_reference = models.CharField(
        max_length=100, blank=True, verbose_name="Référence bancaire"
    )
    notes = models.TextField(blank=True, verbose_name="Notes")

    # Validation
    is_validated = models.BooleanField(default=False, verbose_name="Validé")
    validated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Validé par",
    )
    validated_date = models.DateField(
        null=True, blank=True, verbose_name="Date de validation"
    )

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ["-payment_date"]

    def __str__(self):
        return f"{self.reference} - {self.amount} DA"

    def save(self, *args, **kwargs):
        if not self.reference:
            from apps.core.utils import generate_next_number

            self.reference = generate_next_number(Payment, "reference", "PAY-", 6)

        super().save(*args, **kwargs)

        # Update invoice amount paid
        if self.is_validated:
            self.invoice.amount_paid = self.invoice.payments.filter(
                is_validated=True
            ).aggregate(total=models.Sum("amount"))["total"] or Decimal("0.00")
            self.invoice.save()


class Expense(TimestampedModel):
    """Expense tracking for operational costs"""

    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence")
    description = models.CharField(max_length=200, verbose_name="Description")

    # Expense categorization
    category = models.CharField(
        max_length=50,
        choices=[
            ("transport", "Transport"),
            ("hebergement", "Hébergement"),
            ("materiel", "Matériel"),
            ("formation", "Formation"),
            ("marketing", "Marketing"),
            ("bureau", "Frais de bureau"),
            ("telecommunication", "Télécommunication"),
            ("assurance", "Assurance"),
            ("maintenance", "Maintenance"),
            ("sous_traitance", "Sous-traitance"),
            ("autre", "Autre"),
        ],
        verbose_name="Catégorie",
    )

    # Financial information
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Montant (DA)"
    )
    tax_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, verbose_name="TVA récupérable (DA)"
    )

    # Dates
    expense_date = models.DateField(verbose_name="Date de dépense")

    # Allocation
    allocation_type = models.CharField(
        max_length=20,
        choices=[
            ("formation", "Formation spécifique"),
            ("etude", "Projet d'étude"),
            ("general", "Frais généraux"),
        ],
        default="general",
        verbose_name="Type d'allocation",
    )

    # Optional links for direct allocation
    formation_session = models.ForeignKey(
        "formations.Session",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Session de formation",
    )
    etude_project = models.ForeignKey(
        "etudes.StudyProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Projet d'étude",
    )

    # Documentation
    receipt = models.FileField(
        upload_to="expenses/", null=True, blank=True, verbose_name="Justificatif"
    )
    supplier = models.CharField(max_length=100, blank=True, verbose_name="Fournisseur")

    # Approval workflow
    status = models.CharField(
        max_length=20,
        choices=[
            ("brouillon", "Brouillon"),
            ("en_attente", "En attente d'approbation"),
            ("approuve", "Approuvé"),
            ("rejete", "Rejeté"),
            ("rembourse", "Remboursé"),
        ],
        default="brouillon",
        verbose_name="Statut",
    )

    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_expenses",
        verbose_name="Approuvé par",
    )
    approved_date = models.DateField(
        null=True, blank=True, verbose_name="Date d'approbation"
    )

    # Additional information
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Dépense"
        verbose_name_plural = "Dépenses"
        ordering = ["-expense_date"]

    def __str__(self):
        return f"{self.reference} - {self.description} ({self.amount} DA)"

    def save(self, *args, **kwargs):
        if not self.reference:
            from apps.core.utils import generate_next_number

            self.reference = generate_next_number(Expense, "reference", "EXP-", 6)

        super().save(*args, **kwargs)

    @property
    def net_amount(self):
        """Amount excluding recoverable tax"""
        return self.amount - self.tax_amount

    def can_be_approved(self):
        """Check if expense can be approved"""
        return self.status == "en_attente"

    def approve(self, user):
        """Approve expense"""
        if self.can_be_approved():
            self.status = "approuve"
            self.approved_by = user
            from django.utils import timezone

            self.approved_date = timezone.now().date()
            self.save()


class Receipt(TimestampedModel):
    """Receipt/Reçu for payments received"""

    reference = models.CharField(max_length=50, unique=True, verbose_name="Référence")
    payment = models.OneToOneField(
        Payment, on_delete=models.CASCADE, verbose_name="Paiement"
    )

    # Receipt details
    receipt_date = models.DateField(auto_now_add=True, verbose_name="Date du reçu")
    amount = models.DecimalField(
        max_digits=12, decimal_places=2, verbose_name="Montant (DA)"
    )

    # Additional information
    notes = models.TextField(blank=True, verbose_name="Notes")

    class Meta:
        verbose_name = "Reçu"
        verbose_name_plural = "Reçus"
        ordering = ["-receipt_date"]

    def __str__(self):
        return f"{self.reference} - {self.amount} DA"

    def save(self, *args, **kwargs):
        if not self.reference:
            from apps.core.utils import generate_next_number

            self.reference = generate_next_number(Receipt, "reference", "REC-", 6)

        # Set amount from payment
        if self.payment:
            self.amount = self.payment.amount

        super().save(*args, **kwargs)
