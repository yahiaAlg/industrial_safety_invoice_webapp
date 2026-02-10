"""
Forms for client and participant management
"""
from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column, Div
from .models import Client, Participant, ClientContact, ClientInteraction
from apps.core.utils import validate_algerian_phone

class ClientForm(forms.ModelForm):
    """Form for creating and editing clients"""
    
    class Meta:
        model = Client
        fields = [
            'name', 'client_type', 'contact_person', 'email', 'phone', 'mobile', 'website',
            'address_line1', 'address_line2', 'city', 'postal_code', 'state_province',
            'registration_number', 'tax_id', 'industry', 'employee_count',
            'payment_terms_days', 'credit_limit', 'notes', 'is_active'
        ]
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
            'address_line1': forms.TextInput(attrs={'placeholder': 'Adresse principale'}),
            'address_line2': forms.TextInput(attrs={'placeholder': 'Complément d\'adresse'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                Row(
                    Column('name', css_class='col-md-8'),
                    Column('client_type', css_class='col-md-4')
                ),
                Row(
                    Column('contact_person', css_class='col-md-6'),
                    Column('email', css_class='col-md-6')
                ),
                Row(
                    Column('phone', css_class='col-md-4'),
                    Column('mobile', css_class='col-md-4'),
                    Column('website', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Adresse',
                'address_line1',
                'address_line2',
                Row(
                    Column('city', css_class='col-md-4'),
                    Column('postal_code', css_class='col-md-3'),
                    Column('state_province', css_class='col-md-5')
                )
            ),
            Fieldset(
                'Informations commerciales',
                Row(
                    Column('registration_number', css_class='col-md-6'),
                    Column('tax_id', css_class='col-md-6')
                ),
                Row(
                    Column('industry', css_class='col-md-6'),
                    Column('employee_count', css_class='col-md-6')
                ),
                Row(
                    Column('payment_terms_days', css_class='col-md-6'),
                    Column('credit_limit', css_class='col-md-6')
                )
            ),
            'notes',
            'is_active',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone and not validate_algerian_phone(phone):
            raise ValidationError("Format de téléphone invalide.")
        return phone
    
    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if mobile and not validate_algerian_phone(mobile):
            raise ValidationError("Format de mobile invalide.")
        return mobile

class ParticipantForm(forms.ModelForm):
    """Form for creating and editing participants"""
    
    class Meta:
        model = Participant
        fields = [
            'first_name', 'last_name', 'date_of_birth', 'gender',
            'email', 'phone', 'mobile', 'address', 'city', 'state_province',
            'company', 'job_title', 'department', 'experience_years', 'education_level',
            'medical_conditions', 'emergency_contact_name', 'emergency_contact_phone',
            'notes', 'is_active'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 2}),
            'medical_conditions': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations personnelles',
                Row(
                    Column('first_name', css_class='col-md-6'),
                    Column('last_name', css_class='col-md-6')
                ),
                Row(
                    Column('date_of_birth', css_class='col-md-4'),
                    Column('gender', css_class='col-md-4'),
                    Column('education_level', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Contact',
                'email',
                Row(
                    Column('phone', css_class='col-md-6'),
                    Column('mobile', css_class='col-md-6')
                ),
                'address',
                Row(
                    Column('city', css_class='col-md-6'),
                    Column('state_province', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Informations professionnelles',
                'company',
                Row(
                    Column('job_title', css_class='col-md-6'),
                    Column('department', css_class='col-md-6')
                ),
                'experience_years'
            ),
            Fieldset(
                'Informations médicales et urgence',
                'medical_conditions',
                Row(
                    Column('emergency_contact_name', css_class='col-md-6'),
                    Column('emergency_contact_phone', css_class='col-md-6')
                )
            ),
            'notes',
            'is_active',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone and not validate_algerian_phone(phone):
            raise ValidationError("Format de téléphone invalide.")
        return phone
    
    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if mobile and not validate_algerian_phone(mobile):
            raise ValidationError("Format de mobile invalide.")
        return mobile
    
    def clean_emergency_contact_phone(self):
        phone = self.cleaned_data.get('emergency_contact_phone')
        if phone and not validate_algerian_phone(phone):
            raise ValidationError("Format de téléphone d'urgence invalide.")
        return phone

class ClientContactForm(forms.ModelForm):
    """Form for client contacts"""
    
    class Meta:
        model = ClientContact
        fields = ['name', 'position', 'email', 'phone', 'mobile', 'is_primary', 'is_billing', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-6'),
                Column('position', css_class='col-md-6')
            ),
            'email',
            Row(
                Column('phone', css_class='col-md-6'),
                Column('mobile', css_class='col-md-6')
            ),
            Row(
                Column('is_primary', css_class='col-md-6'),
                Column('is_billing', css_class='col-md-6')
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class ClientInteractionForm(forms.ModelForm):
    """Form for recording client interactions"""
    
    class Meta:
        model = ClientInteraction
        fields = ['interaction_type', 'subject', 'description', 'contact_person', 'follow_up_date', 'is_completed']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'follow_up_date': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('interaction_type', css_class='col-md-6'),
                Column('contact_person', css_class='col-md-6')
            ),
            'subject',
            'description',
            Row(
                Column('follow_up_date', css_class='col-md-6'),
                Column('is_completed', css_class='col-md-6')
            ),
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class ParticipantSearchForm(forms.Form):
    """Form for searching participants"""
    search = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nom, prénom, email...'})
    )
    company = forms.ModelChoiceField(
        queryset=Client.objects.filter(is_active=True),
        required=False,
        empty_label="Toutes les entreprises"
    )
    city = forms.CharField(max_length=100, required=False)
    is_active = forms.ChoiceField(
        choices=[('', 'Tous'), ('true', 'Actifs'), ('false', 'Inactifs')],
        required=False
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'GET'
        self.helper.layout = Layout(
            Row(
                Column('search', css_class='col-md-4'),
                Column('company', css_class='col-md-3'),
                Column('city', css_class='col-md-3'),
                Column('is_active', css_class='col-md-2')
            ),
            Submit('submit', 'Rechercher', css_class='btn btn-primary')
        )