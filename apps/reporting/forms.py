"""
Forms for reporting and analytics
"""
from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column
from .models import ReportTemplate, Dashboard, KPIDefinition
from datetime import datetime, timedelta

class ReportParametersForm(forms.Form):
    """Dynamic form for report parameters"""
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Du"
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Au"
    )
    
    period_type = forms.ChoiceField(
        choices=[
            ('', 'Période personnalisée'),
            ('today', 'Aujourd\'hui'),
            ('yesterday', 'Hier'),
            ('this_week', 'Cette semaine'),
            ('last_week', 'Semaine dernière'),
            ('this_month', 'Ce mois'),
            ('last_month', 'Mois dernier'),
            ('this_quarter', 'Ce trimestre'),
            ('last_quarter', 'Trimestre dernier'),
            ('this_year', 'Cette année'),
            ('last_year', 'Année dernière')
        ],
        required=False,
        label="Période prédéfinie"
    )
    
    division = forms.ChoiceField(
        choices=[
            ('all', 'Toutes'),
            ('formation', 'Formations'),
            ('etude', 'Études')
        ],
        initial='all',
        label="Division"
    )
    
    client = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Tous les clients",
        label="Client"
    )
    
    format = forms.ChoiceField(
        choices=[
            ('html', 'Affichage web'),
            ('pdf', 'PDF'),
            ('excel', 'Excel'),
            ('csv', 'CSV')
        ],
        initial='html',
        label="Format de sortie"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set client queryset
        from apps.clients.models import Client
        self.fields['client'].queryset = Client.objects.filter(is_active=True).order_by('name')
        
        # Set default dates
        today = datetime.now().date()
        first_day_month = today.replace(day=1)
        self.fields['date_from'].initial = first_day_month
        self.fields['date_to'].initial = today
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('period_type', css_class='col-md-4'),
                Column('date_from', css_class='col-md-4'),
                Column('date_to', css_class='col-md-4')
            ),
            Row(
                Column('division', css_class='col-md-4'),
                Column('client', css_class='col-md-4'),
                Column('format', css_class='col-md-4')
            ),
            Submit('generate', 'Générer le rapport', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        period_type = cleaned_data.get('period_type')
        date_from = cleaned_data.get('date_from')
        date_to = cleaned_data.get('date_to')
        
        # Set dates based on period type
        if period_type:
            today = datetime.now().date()
            
            if period_type == 'today':
                cleaned_data['date_from'] = today
                cleaned_data['date_to'] = today
            elif period_type == 'yesterday':
                yesterday = today - timedelta(days=1)
                cleaned_data['date_from'] = yesterday
                cleaned_data['date_to'] = yesterday
            elif period_type == 'this_week':
                start_week = today - timedelta(days=today.weekday())
                cleaned_data['date_from'] = start_week
                cleaned_data['date_to'] = today
            elif period_type == 'last_week':
                start_last_week = today - timedelta(days=today.weekday() + 7)
                end_last_week = start_last_week + timedelta(days=6)
                cleaned_data['date_from'] = start_last_week
                cleaned_data['date_to'] = end_last_week
            elif period_type == 'this_month':
                cleaned_data['date_from'] = today.replace(day=1)
                cleaned_data['date_to'] = today
            elif period_type == 'last_month':
                first_this_month = today.replace(day=1)
                last_day_last_month = first_this_month - timedelta(days=1)
                first_last_month = last_day_last_month.replace(day=1)
                cleaned_data['date_from'] = first_last_month
                cleaned_data['date_to'] = last_day_last_month
        
        # Validate custom date range
        if not period_type:
            if not date_from or not date_to:
                raise ValidationError("Les dates de début et fin sont requises pour une période personnalisée.")
            if date_from > date_to:
                raise ValidationError("La date de début doit être antérieure à la date de fin.")
        
        return cleaned_data

class FinancialReportForm(forms.Form):
    """Form for financial reports"""
    report_type = forms.ChoiceField(
        choices=[
            ('revenue', 'Chiffre d\'affaires'),
            ('expenses', 'Dépenses'),
            ('margin', 'Analyse de marge'),
            ('cash_flow', 'Flux de trésorerie'),
            ('receivables', 'Créances clients'),
            ('profitability', 'Rentabilité par service')
        ],
        label="Type de rapport"
    )
    
    comparison = forms.ChoiceField(
        choices=[
            ('none', 'Aucune'),
            ('previous_period', 'Période précédente'),
            ('previous_year', 'Année précédente'),
            ('budget', 'Budget')
        ],
        initial='previous_period',
        label="Comparaison"
    )
    
    breakdown = forms.ChoiceField(
        choices=[
            ('none', 'Aucun'),
            ('division', 'Par division'),
            ('client', 'Par client'),
            ('month', 'Par mois'),
            ('quarter', 'Par trimestre')
        ],
        initial='division',
        label="Répartition"
    )
    
    include_charts = forms.BooleanField(
        initial=True,
        required=False,
        label="Inclure les graphiques"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('report_type', css_class='col-md-6'),
                Column('comparison', css_class='col-md-6')
            ),
            Row(
                Column('breakdown', css_class='col-md-6'),
                Column('include_charts', css_class='col-md-6')
            ),
            Submit('generate', 'Générer', css_class='btn btn-primary')
        )

class OperationalReportForm(forms.Form):
    """Form for operational reports"""
    report_type = forms.ChoiceField(
        choices=[
            ('sessions', 'Sessions de formation'),
            ('projects', 'Projets d\'études'),
            ('resources', 'Utilisation des ressources'),
            ('performance', 'Performance opérationnelle'),
            ('quality', 'Indicateurs qualité')
        ],
        label="Type de rapport"
    )
    
    metrics = forms.MultipleChoiceField(
        choices=[
            ('completion_rate', 'Taux de complétion'),
            ('utilization', 'Taux d\'utilisation'),
            ('satisfaction', 'Satisfaction client'),
            ('delays', 'Retards'),
            ('cancellations', 'Annulations')
        ],
        widget=forms.CheckboxSelectMultiple,
        label="Métriques à inclure"
    )
    
    grouping = forms.ChoiceField(
        choices=[
            ('none', 'Aucun'),
            ('trainer', 'Par formateur'),
            ('engineer', 'Par ingénieur'),
            ('formation', 'Par formation'),
            ('client', 'Par client'),
            ('month', 'Par mois')
        ],
        initial='none',
        label="Regroupement"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'report_type',
            'metrics',
            'grouping',
            Submit('generate', 'Générer', css_class='btn btn-primary')
        )

class DashboardForm(forms.ModelForm):
    """Form for creating/editing dashboards"""
    
    class Meta:
        model = Dashboard
        fields = ['name', 'description', 'is_shared', 'shared_with_roles', 'auto_refresh', 'refresh_interval']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'shared_with_roles': forms.CheckboxSelectMultiple(),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set role choices
        from apps.accounts.models import UserProfile
        self.fields['shared_with_roles'].choices = UserProfile.UserRole.choices
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'name',
            'description',
            Row(
                Column('is_shared', css_class='col-md-6'),
                Column('auto_refresh', css_class='col-md-6')
            ),
            'shared_with_roles',
            'refresh_interval',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class KPIDefinitionForm(forms.ModelForm):
    """Form for creating/editing KPI definitions"""
    
    class Meta:
        model = KPIDefinition
        fields = [
            'name', 'description', 'category', 'calculation_method', 'formula',
            'unit', 'format_type', 'target_value', 'warning_threshold', 'critical_threshold',
            'update_frequency', 'is_active'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'calculation_method': forms.Textarea(attrs={'rows': 4}),
            'formula': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                'name',
                'description',
                Row(
                    Column('category', css_class='col-md-6'),
                    Column('format_type', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Calcul',
                'calculation_method',
                'formula',
                'unit'
            ),
            Fieldset(
                'Seuils et cibles',
                Row(
                    Column('target_value', css_class='col-md-4'),
                    Column('warning_threshold', css_class='col-md-4'),
                    Column('critical_threshold', css_class='col-md-4')
                )
            ),
            Fieldset(
                'Configuration',
                Row(
                    Column('update_frequency', css_class='col-md-6'),
                    Column('is_active', css_class='col-md-6')
                )
            ),
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class ReportScheduleForm(forms.Form):
    """Form for scheduling reports"""
    frequency = forms.ChoiceField(
        choices=[
            ('daily', 'Quotidien'),
            ('weekly', 'Hebdomadaire'),
            ('monthly', 'Mensuel'),
            ('quarterly', 'Trimestriel')
        ],
        label="Fréquence"
    )
    
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Date de début"
    )
    
    time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        initial='09:00',
        label="Heure d'exécution"
    )
    
    recipients = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Adresses email séparées par des virgules'}),
        label="Destinataires"
    )
    
    format = forms.ChoiceField(
        choices=[
            ('pdf', 'PDF'),
            ('excel', 'Excel'),
            ('csv', 'CSV')
        ],
        initial='pdf',
        label="Format"
    )
    
    is_active = forms.BooleanField(
        initial=True,
        required=False,
        label="Actif"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('frequency', css_class='col-md-6'),
                Column('format', css_class='col-md-6')
            ),
            Row(
                Column('start_date', css_class='col-md-6'),
                Column('time', css_class='col-md-6')
            ),
            'recipients',
            'is_active',
            Submit('schedule', 'Programmer', css_class='btn btn-primary')
        )
    
    def clean_recipients(self):
        recipients = self.cleaned_data.get('recipients')
        if recipients:
            emails = [email.strip() for email in recipients.split(',')]
            from django.core.validators import validate_email
            from django.core.exceptions import ValidationError as DjangoValidationError
            
            for email in emails:
                try:
                    validate_email(email)
                except DjangoValidationError:
                    raise ValidationError(f"Adresse email invalide: {email}")
        
        return recipients