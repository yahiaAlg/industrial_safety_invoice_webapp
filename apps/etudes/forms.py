"""
Forms for études (industrial safety studies) management
"""
from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column, Div
from .models import StudyType, StudyProject, ProjectPhase, Deliverable, ProjectExpense, ProjectTeam, ProjectMilestone
from apps.core.utils import validate_algerian_phone

class StudyTypeForm(forms.ModelForm):
    """Form for creating and editing study types"""
    
    class Meta:
        model = StudyType
        fields = ['name', 'description', 'typical_duration_days', 'base_price', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'name',
            'description',
            Row(
                Column('typical_duration_days', css_class='col-md-6'),
                Column('base_price', css_class='col-md-6')
            ),
            'is_active',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class StudyProjectForm(forms.ModelForm):
    """Form for creating and editing study projects"""
    
    class Meta:
        model = StudyProject
        fields = [
            'title', 'client', 'study_type', 'description', 'objectives', 'scope',
            'site_location', 'start_date', 'planned_end_date', 'project_manager',
            'estimated_budget', 'priority', 'confidentiality_level', 'notes'
        ]
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'planned_end_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'objectives': forms.Textarea(attrs={'rows': 3}),
            'scope': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filter active clients and engineers
        from apps.clients.models import Client
        from apps.resources.models import Engineer
        self.fields['client'].queryset = Client.objects.filter(is_active=True)
        self.fields['project_manager'].queryset = Engineer.objects.filter(is_active=True)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                'title',
                Row(
                    Column('client', css_class='col-md-6'),
                    Column('study_type', css_class='col-md-6')
                ),
                'site_location'
            ),
            Fieldset(
                'Description du projet',
                'description',
                'objectives',
                'scope'
            ),
            Fieldset(
                'Planification',
                Row(
                    Column('start_date', css_class='col-md-6'),
                    Column('planned_end_date', css_class='col-md-6')
                ),
                'project_manager',
                'estimated_budget'
            ),
            Fieldset(
                'Classification',
                Row(
                    Column('priority', css_class='col-md-6'),
                    Column('confidentiality_level', css_class='col-md-6')
                )
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        planned_end_date = cleaned_data.get('planned_end_date')
        
        if start_date and planned_end_date and start_date > planned_end_date:
            raise ValidationError("La date de fin doit être postérieure à la date de début.")
        
        return cleaned_data

class ProjectPhaseForm(forms.ModelForm):
    """Form for creating and editing project phases"""
    
    class Meta:
        model = ProjectPhase
        fields = [
            'name', 'description', 'order', 'planned_start_date', 'planned_end_date',
            'assigned_engineer', 'estimated_hours', 'deliverables_required',
            'is_billable', 'invoice_amount', 'notes'
        ]
        widgets = {
            'planned_start_date': forms.DateInput(attrs={'type': 'date'}),
            'planned_end_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'deliverables_required': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, project=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project
        
        # Filter active engineers
        from apps.resources.models import Engineer
        self.fields['assigned_engineer'].queryset = Engineer.objects.filter(is_active=True)
        
        if project:
            # Set default order
            last_phase = project.phases.order_by('-order').first()
            if last_phase:
                self.fields['order'].initial = last_phase.order + 1
            else:
                self.fields['order'].initial = 1
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                Row(
                    Column('name', css_class='col-md-8'),
                    Column('order', css_class='col-md-4')
                ),
                'description'
            ),
            Fieldset(
                'Planification',
                Row(
                    Column('planned_start_date', css_class='col-md-6'),
                    Column('planned_end_date', css_class='col-md-6')
                ),
                Row(
                    Column('assigned_engineer', css_class='col-md-6'),
                    Column('estimated_hours', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Livrables et facturation',
                'deliverables_required',
                Row(
                    Column('is_billable', css_class='col-md-6'),
                    Column('invoice_amount', css_class='col-md-6')
                )
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        planned_start_date = cleaned_data.get('planned_start_date')
        planned_end_date = cleaned_data.get('planned_end_date')
        order = cleaned_data.get('order')
        
        if planned_start_date and planned_end_date and planned_start_date > planned_end_date:
            raise ValidationError("La date de fin doit être postérieure à la date de début.")
        
        # Check order uniqueness within project
        if self.project and order:
            existing = ProjectPhase.objects.filter(project=self.project, order=order)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise ValidationError(f"L'ordre {order} est déjà utilisé dans ce projet.")
        
        return cleaned_data

class DeliverableForm(forms.ModelForm):
    """Form for creating and editing deliverables"""
    
    class Meta:
        model = Deliverable
        fields = ['name', 'description', 'type', 'file', 'version', 'due_date']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-8'),
                Column('type', css_class='col-md-4')
            ),
            'description',
            Row(
                Column('file', css_class='col-md-6'),
                Column('version', css_class='col-md-3'),
                Column('due_date', css_class='col-md-3')
            ),
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class ProjectExpenseForm(forms.ModelForm):
    """Form for recording project expenses"""
    
    class Meta:
        model = ProjectExpense
        fields = ['phase', 'description', 'category', 'amount', 'expense_date', 'receipt', 'notes']
        widgets = {
            'expense_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, project=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project
        
        if project:
            # Filter phases for this project
            self.fields['phase'].queryset = project.phases.all()
            self.fields['phase'].required = False
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('description', css_class='col-md-6'),
                Column('category', css_class='col-md-6')
            ),
            Row(
                Column('amount', css_class='col-md-4'),
                Column('expense_date', css_class='col-md-4'),
                Column('phase', css_class='col-md-4')
            ),
            'receipt',
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class ProjectTeamForm(forms.ModelForm):
    """Form for managing project team members"""
    
    class Meta:
        model = ProjectTeam
        fields = ['engineer', 'role', 'start_date', 'end_date', 'allocation_percentage', 'notes']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, project=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.project = project
        
        # Filter active engineers
        from apps.resources.models import Engineer
        self.fields['engineer'].queryset = Engineer.objects.filter(is_active=True)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('engineer', css_class='col-md-6'),
                Column('role', css_class='col-md-6')
            ),
            Row(
                Column('start_date', css_class='col-md-4'),
                Column('end_date', css_class='col-md-4'),
                Column('allocation_percentage', css_class='col-md-4')
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean_engineer(self):
        engineer = self.cleaned_data.get('engineer')
        
        if self.project and engineer:
            # Check if engineer is already in the team
            existing = ProjectTeam.objects.filter(project=self.project, engineer=engineer, is_active=True)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise ValidationError("Cet ingénieur fait déjà partie de l'équipe du projet.")
        
        return engineer

class ProjectMilestoneForm(forms.ModelForm):
    """Form for creating project milestones"""
    
    class Meta:
        model = ProjectMilestone
        fields = ['name', 'description', 'planned_date', 'is_critical']
        widgets = {
            'planned_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'name',
            'description',
            Row(
                Column('planned_date', css_class='col-md-6'),
                Column('is_critical', css_class='col-md-6')
            ),
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class ProjectSearchForm(forms.Form):
    """Form for searching projects"""
    search = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Titre, référence, client...'})
    )
    status = forms.ChoiceField(
        choices=[('', 'Tous')] + StudyProject._meta.get_field('status').choices,
        required=False
    )
    client = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Tous les clients"
    )
    project_manager = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Tous les chefs de projet"
    )
    priority = forms.ChoiceField(
        choices=[('', 'Toutes')] + StudyProject._meta.get_field('priority').choices,
        required=False
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set querysets
        from apps.clients.models import Client
        from apps.resources.models import Engineer
        self.fields['client'].queryset = Client.objects.filter(is_active=True).order_by('name')
        self.fields['project_manager'].queryset = Engineer.objects.filter(is_active=True).order_by('user__last_name')
        
        self.helper = FormHelper()
        self.helper.form_method = 'GET'
        self.helper.layout = Layout(
            Row(
                Column('search', css_class='col-md-3'),
                Column('status', css_class='col-md-2'),
                Column('client', css_class='col-md-3'),
                Column('project_manager', css_class='col-md-2'),
                Column('priority', css_class='col-md-2')
            ),
            Submit('submit', 'Rechercher', css_class='btn btn-primary')
        )