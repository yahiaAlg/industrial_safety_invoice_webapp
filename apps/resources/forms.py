"""
Forms for resource management
"""
from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column
from .models import Trainer, Engineer, Equipment, EquipmentMaintenance, ResourceAllocation
from apps.core.utils import validate_algerian_phone

class TrainerForm(forms.ModelForm):
    """Form for creating and editing trainers"""
    first_name = forms.CharField(max_length=150, label="Prénom")
    last_name = forms.CharField(max_length=150, label="Nom")
    email = forms.EmailField(label="Email")
    
    class Meta:
        model = Trainer
        fields = [
            'employee_id', 'specializations', 'certifications', 'experience_years',
            'phone', 'mobile', 'emergency_contact', 'emergency_phone',
            'hourly_rate', 'daily_rate', 'is_external', 'max_sessions_per_month',
            'bio', 'photo', 'notes', 'is_active'
        ]
        widgets = {
            'specializations': forms.Textarea(attrs={'rows': 3}),
            'certifications': forms.Textarea(attrs={'rows': 2}),
            'bio': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations personnelles',
                Row(
                    Column('first_name', css_class='col-md-6'),
                    Column('last_name', css_class='col-md-6')
                ),
                Row(
                    Column('email', css_class='col-md-6'),
                    Column('employee_id', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Contact',
                Row(
                    Column('phone', css_class='col-md-6'),
                    Column('mobile', css_class='col-md-6')
                ),
                Row(
                    Column('emergency_contact', css_class='col-md-6'),
                    Column('emergency_phone', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Compétences professionnelles',
                'specializations',
                'certifications',
                'experience_years'
            ),
            Fieldset(
                'Tarification et disponibilité',
                Row(
                    Column('hourly_rate', css_class='col-md-4'),
                    Column('daily_rate', css_class='col-md-4'),
                    Column('max_sessions_per_month', css_class='col-md-4')
                ),
                Row(
                    Column('is_external', css_class='col-md-6'),
                    Column('is_active', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Informations complémentaires',
                'bio',
                'photo',
                'notes'
            ),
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
    
    def clean_emergency_phone(self):
        phone = self.cleaned_data.get('emergency_phone')
        if phone and not validate_algerian_phone(phone):
            raise ValidationError("Format de téléphone d'urgence invalide.")
        return phone

class EngineerForm(forms.ModelForm):
    """Form for creating and editing engineers"""
    first_name = forms.CharField(max_length=150, label="Prénom")
    last_name = forms.CharField(max_length=150, label="Nom")
    email = forms.EmailField(label="Email")
    
    class Meta:
        model = Engineer
        fields = [
            'employee_id', 'specializations', 'certifications', 'experience_years',
            'engineering_degree', 'professional_license',
            'phone', 'mobile', 'emergency_contact', 'emergency_phone',
            'hourly_rate', 'daily_rate', 'is_external', 'max_projects',
            'bio', 'photo', 'notes', 'is_active'
        ]
        widgets = {
            'specializations': forms.Textarea(attrs={'rows': 3}),
            'certifications': forms.Textarea(attrs={'rows': 2}),
            'bio': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations personnelles',
                Row(
                    Column('first_name', css_class='col-md-6'),
                    Column('last_name', css_class='col-md-6')
                ),
                Row(
                    Column('email', css_class='col-md-6'),
                    Column('employee_id', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Contact',
                Row(
                    Column('phone', css_class='col-md-6'),
                    Column('mobile', css_class='col-md-6')
                ),
                Row(
                    Column('emergency_contact', css_class='col-md-6'),
                    Column('emergency_phone', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Formation et compétences',
                'engineering_degree',
                'professional_license',
                'specializations',
                'certifications',
                'experience_years'
            ),
            Fieldset(
                'Tarification et disponibilité',
                Row(
                    Column('hourly_rate', css_class='col-md-4'),
                    Column('daily_rate', css_class='col-md-4'),
                    Column('max_projects', css_class='col-md-4')
                ),
                Row(
                    Column('is_external', css_class='col-md-6'),
                    Column('is_active', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Informations complémentaires',
                'bio',
                'photo',
                'notes'
            ),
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
    
    def clean_emergency_phone(self):
        phone = self.cleaned_data.get('emergency_phone')
        if phone and not validate_algerian_phone(phone):
            raise ValidationError("Format de téléphone d'urgence invalide.")
        return phone

class EquipmentForm(forms.ModelForm):
    """Form for creating and editing equipment"""
    
    class Meta:
        model = Equipment
        fields = [
            'name', 'equipment_type', 'serial_number', 'model', 'manufacturer',
            'description', 'specifications', 'purchase_date', 'purchase_price',
            'current_value', 'status', 'location', 'responsible_person',
            'last_maintenance_date', 'next_maintenance_date', 'maintenance_notes',
            'notes', 'is_active'
        ]
        widgets = {
            'purchase_date': forms.DateInput(attrs={'type': 'date'}),
            'last_maintenance_date': forms.DateInput(attrs={'type': 'date'}),
            'next_maintenance_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'specifications': forms.Textarea(attrs={'rows': 3}),
            'maintenance_notes': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                Row(
                    Column('name', css_class='col-md-6'),
                    Column('equipment_type', css_class='col-md-6')
                ),
                Row(
                    Column('serial_number', css_class='col-md-4'),
                    Column('model', css_class='col-md-4'),
                    Column('manufacturer', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Description technique',
                'description',
                'specifications'
            ),
            Fieldset(
                'Informations financières',
                Row(
                    Column('purchase_date', css_class='col-md-4'),
                    Column('purchase_price', css_class='col-md-4'),
                    Column('current_value', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Statut et localisation',
                Row(
                    Column('status', css_class='col-md-6'),
                    Column('location', css_class='col-md-6')
                ),
                'responsible_person'
            ),
            Fieldset(
                'Maintenance',
                Row(
                    Column('last_maintenance_date', css_class='col-md-6'),
                    Column('next_maintenance_date', css_class='col-md-6')
                ),
                'maintenance_notes'
            ),
            'notes',
            'is_active',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class EquipmentMaintenanceForm(forms.ModelForm):
    """Form for recording equipment maintenance"""
    
    class Meta:
        model = EquipmentMaintenance
        fields = [
            'maintenance_type', 'maintenance_date', 'performed_by', 'description',
            'cost', 'parts_replaced', 'supplier', 'next_maintenance_date',
            'receipt', 'notes'
        ]
        widgets = {
            'maintenance_date': forms.DateInput(attrs={'type': 'date'}),
            'next_maintenance_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'parts_replaced': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                Row(
                    Column('maintenance_type', css_class='col-md-6'),
                    Column('maintenance_date', css_class='col-md-6')
                ),
                'performed_by',
                'description'
            ),
            Fieldset(
                'Coût et pièces',
                Row(
                    Column('cost', css_class='col-md-6'),
                    Column('supplier', css_class='col-md-6')
                ),
                'parts_replaced'
            ),
            Fieldset(
                'Planification',
                'next_maintenance_date'
            ),
            'receipt',
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class ResourceAllocationForm(forms.ModelForm):
    """Form for allocating resources"""
    
    class Meta:
        model = ResourceAllocation
        fields = [
            'resource_type', 'trainer', 'engineer', 'equipment',
            'start_date', 'end_date', 'allocation_percentage',
            'formation_session', 'etude_project', 'status', 'notes'
        ]
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filter active resources
        self.fields['trainer'].queryset = Trainer.objects.filter(is_active=True)
        self.fields['engineer'].queryset = Engineer.objects.filter(is_active=True)
        self.fields['equipment'].queryset = Equipment.objects.filter(is_active=True)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Type de ressource',
                'resource_type',
                Row(
                    Column('trainer', css_class='col-md-4'),
                    Column('engineer', css_class='col-md-4'),
                    Column('equipment', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Période d\'allocation',
                Row(
                    Column('start_date', css_class='col-md-4'),
                    Column('end_date', css_class='col-md-4'),
                    Column('allocation_percentage', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Service assigné',
                Row(
                    Column('formation_session', css_class='col-md-6'),
                    Column('etude_project', css_class='col-md-6')
                )
            ),
            'status',
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        resource_type = cleaned_data.get('resource_type')
        trainer = cleaned_data.get('trainer')
        engineer = cleaned_data.get('engineer')
        equipment = cleaned_data.get('equipment')
        formation_session = cleaned_data.get('formation_session')
        etude_project = cleaned_data.get('etude_project')
        
        # Validate resource selection based on type
        if resource_type == 'trainer' and not trainer:
            raise ValidationError("Un formateur doit être sélectionné.")
        elif resource_type == 'engineer' and not engineer:
            raise ValidationError("Un ingénieur doit être sélectionné.")
        elif resource_type == 'equipment' and not equipment:
            raise ValidationError("Un équipement doit être sélectionné.")
        
        # Ensure exactly one service is selected
        services = [formation_session, etude_project]
        selected_services = [s for s in services if s is not None]
        
        if len(selected_services) != 1:
            raise ValidationError("Exactement un service doit être sélectionné.")
        
        return cleaned_data

class ResourceSearchForm(forms.Form):
    """Form for searching resources"""
    search = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nom, spécialisation...'})
    )
    resource_type = forms.ChoiceField(
        choices=[
            ('', 'Tous'),
            ('trainer', 'Formateurs'),
            ('engineer', 'Ingénieurs'),
            ('equipment', 'Équipements')
        ],
        required=False
    )
    is_active = forms.ChoiceField(
        choices=[('', 'Tous'), ('true', 'Actifs'), ('false', 'Inactifs')],
        required=False
    )
    is_external = forms.ChoiceField(
        choices=[('', 'Tous'), ('true', 'Externes'), ('false', 'Internes')],
        required=False
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'GET'
        self.helper.layout = Layout(
            Row(
                Column('search', css_class='col-md-4'),
                Column('resource_type', css_class='col-md-3'),
                Column('is_active', css_class='col-md-2'),
                Column('is_external', css_class='col-md-3')
            ),
            Submit('submit', 'Rechercher', css_class='btn btn-primary')
        )