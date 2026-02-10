"""
Forms for formations management
"""
from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column, Div
from .models import Formation, FormationCategory, Session, TrainingRoom, Enrollment, SessionMaterial

class FormationForm(forms.ModelForm):
    """Form for creating and editing formations"""
    
    class Meta:
        model = Formation
        fields = [
            'name', 'code', 'category', 'description', 'objectives', 'prerequisites', 'target_audience',
            'duration_days', 'duration_hours', 'max_participants', 'min_participants',
            'price_per_participant', 'group_price', 'program_outline', 'materials_included',
            'equipment_required', 'certification_type', 'certification_validity_years',
            'is_active', 'is_public'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'objectives': forms.Textarea(attrs={'rows': 3}),
            'prerequisites': forms.Textarea(attrs={'rows': 2}),
            'target_audience': forms.Textarea(attrs={'rows': 2}),
            'program_outline': forms.Textarea(attrs={'rows': 5}),
            'materials_included': forms.Textarea(attrs={'rows': 2}),
            'equipment_required': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informations générales',
                Row(
                    Column('name', css_class='col-md-8'),
                    Column('code', css_class='col-md-4')
                ),
                'category',
                'description',
                'objectives'
            ),
            Fieldset(
                'Public et prérequis',
                'target_audience',
                'prerequisites'
            ),
            Fieldset(
                'Durée et capacité',
                Row(
                    Column('duration_days', css_class='col-md-3'),
                    Column('duration_hours', css_class='col-md-3'),
                    Column('min_participants', css_class='col-md-3'),
                    Column('max_participants', css_class='col-md-3')
                )
            ),
            Fieldset(
                'Tarification',
                Row(
                    Column('price_per_participant', css_class='col-md-6'),
                    Column('group_price', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Programme et supports',
                'program_outline',
                'materials_included',
                'equipment_required'
            ),
            Fieldset(
                'Certification',
                Row(
                    Column('certification_type', css_class='col-md-6'),
                    Column('certification_validity_years', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Statut',
                Row(
                    Column('is_active', css_class='col-md-6'),
                    Column('is_public', css_class='col-md-6')
                )
            ),
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        min_participants = cleaned_data.get('min_participants')
        max_participants = cleaned_data.get('max_participants')
        
        if min_participants and max_participants and min_participants > max_participants:
            raise ValidationError("Le nombre minimum ne peut pas être supérieur au maximum.")
        
        return cleaned_data

class SessionForm(forms.ModelForm):
    """Form for creating and editing sessions"""
    
    class Meta:
        model = Session
        fields = [
            'formation', 'start_date', 'end_date', 'start_time', 'end_time',
            'trainer', 'room', 'price_per_participant', 'group_price',
            'notes', 'special_requirements'
        ]
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
            'special_requirements': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filter active trainers and rooms
        from apps.resources.models import Trainer
        self.fields['trainer'].queryset = Trainer.objects.filter(is_active=True)
        self.fields['room'].queryset = TrainingRoom.objects.filter(is_active=True)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Formation et dates',
                'formation',
                Row(
                    Column('start_date', css_class='col-md-6'),
                    Column('end_date', css_class='col-md-6')
                ),
                Row(
                    Column('start_time', css_class='col-md-6'),
                    Column('end_time', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Ressources',
                Row(
                    Column('trainer', css_class='col-md-6'),
                    Column('room', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Tarification (optionnel - surcharge)',
                Row(
                    Column('price_per_participant', css_class='col-md-6'),
                    Column('group_price', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Informations complémentaires',
                'notes',
                'special_requirements'
            ),
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        trainer = cleaned_data.get('trainer')
        room = cleaned_data.get('room')
        
        if start_date and end_date and start_date > end_date:
            raise ValidationError("La date de fin doit être postérieure à la date de début.")
        
        # Check trainer availability
        if trainer and start_date and end_date:
            conflicting_sessions = Session.objects.filter(
                trainer=trainer,
                start_date__lte=end_date,
                end_date__gte=start_date,
                status__in=['planifiee', 'confirmee', 'en_cours']
            )
            
            if self.instance.pk:
                conflicting_sessions = conflicting_sessions.exclude(pk=self.instance.pk)
            
            if conflicting_sessions.exists():
                raise ValidationError(f"Le formateur {trainer} n'est pas disponible pour ces dates.")
        
        # Check room availability
        if room and start_date and end_date:
            if not room.is_available(start_date, end_date, self.instance):
                raise ValidationError(f"La salle {room} n'est pas disponible pour ces dates.")
        
        return cleaned_data

class TrainingRoomForm(forms.ModelForm):
    """Form for creating and editing training rooms"""
    
    class Meta:
        model = TrainingRoom
        fields = [
            'name', 'location', 'capacity', 'equipment', 'features',
            'daily_rate', 'hourly_rate', 'is_active', 'notes'
        ]
        widgets = {
            'equipment': forms.Textarea(attrs={'rows': 3}),
            'features': forms.Textarea(attrs={'rows': 2}),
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
                    Column('location', css_class='col-md-6')
                ),
                'capacity'
            ),
            Fieldset(
                'Équipements et caractéristiques',
                'equipment',
                'features'
            ),
            Fieldset(
                'Tarification',
                Row(
                    Column('daily_rate', css_class='col-md-6'),
                    Column('hourly_rate', css_class='col-md-6')
                )
            ),
            'notes',
            'is_active',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class EnrollmentForm(forms.ModelForm):
    """Form for enrolling participants in sessions"""
    
    class Meta:
        model = Enrollment
        fields = ['participant', 'status', 'price_paid', 'special_needs', 'notes']
        widgets = {
            'special_needs': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, session=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session = session
        
        # Filter active participants
        from apps.clients.models import Participant
        self.fields['participant'].queryset = Participant.objects.filter(is_active=True)
        
        if session:
            # Set default price
            self.fields['price_paid'].initial = session.effective_price_per_participant
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'participant',
            Row(
                Column('status', css_class='col-md-6'),
                Column('price_paid', css_class='col-md-6')
            ),
            'special_needs',
            'notes',
            Submit('submit', 'Inscrire', css_class='btn btn-primary')
        )
    
    def clean_participant(self):
        participant = self.cleaned_data.get('participant')
        
        if self.session and participant:
            # Check if already enrolled
            existing = Enrollment.objects.filter(
                session=self.session,
                participant=participant
            )
            
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                raise ValidationError("Ce participant est déjà inscrit à cette session.")
        
        return participant

class AttendanceForm(forms.ModelForm):
    """Form for marking attendance and evaluation"""
    
    class Meta:
        model = Enrollment
        fields = ['status', 'attendance_percentage', 'final_score', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Limit status choices for attendance
        self.fields['status'].choices = [
            ('presente', 'Présent(e)'),
            ('absente', 'Absent(e)')
        ]
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('status', css_class='col-md-6'),
                Column('attendance_percentage', css_class='col-md-6')
            ),
            'final_score',
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )

class SessionMaterialForm(forms.ModelForm):
    """Form for adding materials to sessions"""
    
    class Meta:
        model = SessionMaterial
        fields = ['name', 'description', 'file', 'url', 'is_required']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'name',
            'description',
            Row(
                Column('file', css_class='col-md-6'),
                Column('url', css_class='col-md-6')
            ),
            'is_required',
            Submit('submit', 'Ajouter', css_class='btn btn-primary')
        )
    
    def clean(self):
        cleaned_data = super().clean()
        file = cleaned_data.get('file')
        url = cleaned_data.get('url')
        
        if not file and not url:
            raise ValidationError("Veuillez fournir soit un fichier, soit un lien.")
        
        return cleaned_data

class FormationSearchForm(forms.Form):
    """Form for searching formations"""
    search = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Nom, code, description...'})
    )
    category = forms.ModelChoiceField(
        queryset=FormationCategory.objects.filter(is_active=True),
        required=False,
        empty_label="Toutes les catégories"
    )
    is_active = forms.ChoiceField(
        choices=[('', 'Toutes'), ('true', 'Actives'), ('false', 'Inactives')],
        required=False
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'GET'
        self.helper.layout = Layout(
            Row(
                Column('search', css_class='col-md-6'),
                Column('category', css_class='col-md-3'),
                Column('is_active', css_class='col-md-3')
            ),
            Submit('submit', 'Rechercher', css_class='btn btn-primary')
        )