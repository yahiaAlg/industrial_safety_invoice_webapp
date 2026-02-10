"""
Client and participant management models
"""
from django.db import models
from django.core.validators import EmailValidator
from apps.core.models import TimestampedModel

class ClientType(models.TextChoices):
    """Types of clients"""
    INDIVIDUAL = 'individuel', 'Individuel'
    COMPANY = 'entreprise', 'Entreprise'
    GOVERNMENT = 'gouvernement', 'Gouvernement'

class Client(TimestampedModel):
    """Client entity for both B2B and B2C"""
    name = models.CharField(max_length=200, verbose_name="Raison sociale")
    client_type = models.CharField(max_length=20, choices=ClientType.choices, default=ClientType.COMPANY, verbose_name="Type")
    
    # Contact information
    contact_person = models.CharField(max_length=100, blank=True, verbose_name="Personne de contact")
    email = models.EmailField(blank=True, verbose_name="Email")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    mobile = models.CharField(max_length=20, blank=True, verbose_name="Mobile")
    website = models.URLField(blank=True, verbose_name="Site web")
    
    # Address
    address_line1 = models.CharField(max_length=200, blank=True, verbose_name="Adresse")
    address_line2 = models.CharField(max_length=200, blank=True, verbose_name="Complément d'adresse")
    city = models.CharField(max_length=100, blank=True, verbose_name="Ville")
    postal_code = models.CharField(max_length=20, blank=True, verbose_name="Code postal")
    state_province = models.CharField(max_length=100, blank=True, verbose_name="Wilaya")
    country = models.CharField(max_length=100, default="Algérie", verbose_name="Pays")
    
    # Business information
    registration_number = models.CharField(max_length=50, blank=True, verbose_name="N° RC")
    tax_id = models.CharField(max_length=50, blank=True, verbose_name="N° NIF")
    industry = models.CharField(max_length=100, blank=True, verbose_name="Secteur d'activité")
    employee_count = models.PositiveIntegerField(null=True, blank=True, verbose_name="Nombre d'employés")
    
    # Relationship management
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    notes = models.TextField(blank=True, verbose_name="Notes")
    
    # Payment terms
    payment_terms_days = models.PositiveIntegerField(default=30, verbose_name="Délai de paiement (jours)")
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Limite de crédit")
    
    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['name']
        
    def __str__(self):
        return self.name
    
    def get_full_address(self):
        """Get formatted address"""
        address_parts = [
            self.address_line1,
            self.address_line2,
            f"{self.postal_code} {self.city}" if self.postal_code and self.city else self.city,
            self.state_province,
            self.country if self.country != "Algérie" else ""
        ]
        return ", ".join([part for part in address_parts if part])
    
    def get_contact_info(self):
        """Get primary contact information"""
        if self.contact_person and self.email:
            return f"{self.contact_person} ({self.email})"
        elif self.contact_person:
            return self.contact_person
        elif self.email:
            return self.email
        else:
            return self.phone or "N/A"
    
    @property
    def total_invoiced(self):
        """Total amount invoiced to this client"""
        from apps.financial.models import Invoice
        return Invoice.objects.filter(client=self).aggregate(
            total=models.Sum('total_amount')
        )['total'] or 0
    
    @property
    def total_paid(self):
        """Total amount paid by this client"""
        from apps.financial.models import Payment
        return Payment.objects.filter(invoice__client=self).aggregate(
            total=models.Sum('amount')
        )['total'] or 0
    
    @property
    def outstanding_balance(self):
        """Outstanding balance for this client"""
        return self.total_invoiced - self.total_paid

class Participant(TimestampedModel):
    """Individual participant in training sessions"""
    # Personal information
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    gender = models.CharField(
        max_length=10, 
        choices=[('M', 'Masculin'), ('F', 'Féminin')], 
        blank=True,
        verbose_name="Genre"
    )
    
    # Contact information
    email = models.EmailField(blank=True, validators=[EmailValidator()], verbose_name="Email")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    mobile = models.CharField(max_length=20, verbose_name="Mobile")
    
    # Address
    address = models.TextField(blank=True, verbose_name="Adresse")
    city = models.CharField(max_length=100, blank=True, verbose_name="Ville")
    state_province = models.CharField(max_length=100, blank=True, verbose_name="Wilaya")
    
    # Professional information
    company = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Entreprise")
    job_title = models.CharField(max_length=100, blank=True, verbose_name="Poste")
    department = models.CharField(max_length=100, blank=True, verbose_name="Département")
    experience_years = models.PositiveIntegerField(null=True, blank=True, verbose_name="Années d'expérience")
    
    # Education
    education_level = models.CharField(
        max_length=50,
        choices=[
            ('primaire', 'Primaire'),
            ('moyen', 'Moyen'),
            ('secondaire', 'Secondaire'),
            ('universitaire', 'Universitaire'),
            ('master', 'Master'),
            ('doctorat', 'Doctorat')
        ],
        blank=True,
        verbose_name="Niveau d'études"
    )
    
    # Medical information (for safety training)
    medical_conditions = models.TextField(blank=True, verbose_name="Conditions médicales")
    emergency_contact_name = models.CharField(max_length=100, blank=True, verbose_name="Contact d'urgence - Nom")
    emergency_contact_phone = models.CharField(max_length=20, blank=True, verbose_name="Contact d'urgence - Téléphone")
    
    # Internal tracking
    participant_id = models.CharField(max_length=20, unique=True, verbose_name="ID Participant")
    is_active = models.BooleanField(default=True, verbose_name="Actif")
    notes = models.TextField(blank=True, verbose_name="Notes")
    
    class Meta:
        verbose_name = "Participant"
        verbose_name_plural = "Participants"
        ordering = ['last_name', 'first_name']
        
    def __str__(self):
        return self.get_full_name()
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_display_name(self):
        """Get display name with company if available"""
        name = self.get_full_name()
        if self.company:
            name += f" ({self.company.name})"
        return name
    
    def save(self, *args, **kwargs):
        if not self.participant_id:
            # Auto-generate participant ID
            from apps.core.utils import generate_next_number
            self.participant_id = generate_next_number(Participant, 'participant_id', 'P', 6)
        super().save(*args, **kwargs)
    
    @property
    def age(self):
        """Calculate age from date of birth"""
        if not self.date_of_birth:
            return None
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
    
    @property
    def completed_formations_count(self):
        """Count of completed formations"""
        from apps.formations.models import Enrollment
        return Enrollment.objects.filter(
            participant=self,
            status='presente',
            session__status='terminee'
        ).count()
    
    def get_primary_contact(self):
        """Get primary contact method"""
        return self.mobile or self.phone or self.email or "N/A"

class ClientContact(TimestampedModel):
    """Additional contacts for a client"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contacts', verbose_name="Client")
    name = models.CharField(max_length=100, verbose_name="Nom complet")
    position = models.CharField(max_length=100, blank=True, verbose_name="Poste")
    email = models.EmailField(blank=True, verbose_name="Email")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    mobile = models.CharField(max_length=20, blank=True, verbose_name="Mobile")
    is_primary = models.BooleanField(default=False, verbose_name="Contact principal")
    is_billing = models.BooleanField(default=False, verbose_name="Contact facturation")
    notes = models.TextField(blank=True, verbose_name="Notes")
    
    class Meta:
        verbose_name = "Contact Client"
        verbose_name_plural = "Contacts Clients"
        
    def __str__(self):
        return f"{self.name} - {self.client.name}"

class ClientInteraction(TimestampedModel):
    """Track interactions with clients"""
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='interactions', verbose_name="Client")
    interaction_type = models.CharField(
        max_length=20,
        choices=[
            ('email', 'Email'),
            ('phone', 'Téléphone'),
            ('meeting', 'Réunion'),
            ('quote', 'Devis'),
            ('complaint', 'Réclamation'),
            ('follow_up', 'Relance'),
            ('other', 'Autre')
        ],
        verbose_name="Type"
    )
    subject = models.CharField(max_length=200, verbose_name="Sujet")
    description = models.TextField(verbose_name="Description")
    contact_person = models.CharField(max_length=100, blank=True, verbose_name="Personne contactée")
    follow_up_date = models.DateField(null=True, blank=True, verbose_name="Date de relance")
    is_completed = models.BooleanField(default=False, verbose_name="Terminé")
    
    class Meta:
        verbose_name = "Interaction Client"
        verbose_name_plural = "Interactions Clients"
        ordering = ['-created_at']
        
    def __str__(self):
        return f"{self.get_interaction_type_display()} - {self.client.name} - {self.subject}"