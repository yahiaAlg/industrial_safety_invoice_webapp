"""
Forms for user account management
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Fieldset, Submit, Row, Column
from .models import UserProfile, UserRole
from apps.core.utils import validate_algerian_phone

class LoginForm(AuthenticationForm):
    """Custom login form with styling"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'username',
            'password',
            Submit('submit', 'Se connecter', css_class='btn btn-primary w-100')
        )
        
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': "Nom d'utilisateur"
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })

class UserProfileForm(forms.ModelForm):
    """Form for editing user profile"""
    first_name = forms.CharField(max_length=150, label="Prénom")
    last_name = forms.CharField(max_length=150, label="Nom")
    email = forms.EmailField(label="Email")
    
    class Meta:
        model = UserProfile
        fields = ['role', 'phone', 'department', 'employee_id', 'is_active', 'notes']
        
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
                'email',
                'phone'
            ),
            Fieldset(
                'Informations professionnelles',
                Row(
                    Column('role', css_class='col-md-6'),
                    Column('department', css_class='col-md-6')
                ),
                'employee_id',
                'is_active'
            ),
            'notes',
            Submit('submit', 'Enregistrer', css_class='btn btn-primary')
        )
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone and not validate_algerian_phone(phone):
            raise ValidationError("Format de téléphone invalide. Utilisez le format algérien.")
        return phone
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        
        # Update User fields
        if profile.user:
            profile.user.first_name = self.cleaned_data['first_name']
            profile.user.last_name = self.cleaned_data['last_name']
            profile.user.email = self.cleaned_data['email']
            if commit:
                profile.user.save()
        
        if commit:
            profile.save()
        return profile

class UserCreateForm(UserCreationForm):
    """Form for creating new users with profile"""
    email = forms.EmailField(required=True, label="Email")
    first_name = forms.CharField(max_length=150, required=True, label="Prénom")
    last_name = forms.CharField(max_length=150, required=True, label="Nom")
    role = forms.ChoiceField(choices=UserRole.choices, label="Rôle")
    phone = forms.CharField(max_length=20, required=False, label="Téléphone")
    department = forms.CharField(max_length=50, required=False, label="Département")
    employee_id = forms.CharField(max_length=20, required=False, label="N° Employé")
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Compte utilisateur',
                'username',
                Row(
                    Column('first_name', css_class='col-md-6'),
                    Column('last_name', css_class='col-md-6')
                ),
                'email',
                Row(
                    Column('password1', css_class='col-md-6'),
                    Column('password2', css_class='col-md-6')
                )
            ),
            Fieldset(
                'Profil professionnel',
                Row(
                    Column('role', css_class='col-md-6'),
                    Column('department', css_class='col-md-6')
                ),
                Row(
                    Column('phone', css_class='col-md-6'),
                    Column('employee_id', css_class='col-md-6')
                )
            ),
            Submit('submit', 'Créer utilisateur', css_class='btn btn-success')
        )
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone and not validate_algerian_phone(phone):
            raise ValidationError("Format de téléphone invalide.")
        return phone
    
    def clean_employee_id(self):
        employee_id = self.cleaned_data.get('employee_id')
        if employee_id and UserProfile.objects.filter(employee_id=employee_id).exists():
            raise ValidationError("Ce numéro d'employé est déjà utilisé.")
        return employee_id
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            
            # Update or create profile
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.role = self.cleaned_data['role']
            profile.phone = self.cleaned_data['phone']
            profile.department = self.cleaned_data['department']
            profile.employee_id = self.cleaned_data['employee_id']
            profile.save()
        
        return user

class ChangePasswordForm(forms.Form):
    """Form for changing user password"""
    current_password = forms.CharField(
        widget=forms.PasswordInput,
        label="Mot de passe actuel"
    )
    new_password = forms.CharField(
        widget=forms.PasswordInput,
        label="Nouveau mot de passe"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label="Confirmer le nouveau mot de passe"
    )
    
    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'current_password',
            'new_password',
            'confirm_password',
            Submit('submit', 'Changer mot de passe', css_class='btn btn-primary')
        )
    
    def clean_current_password(self):
        current_password = self.cleaned_data.get('current_password')
        if not self.user.check_password(current_password):
            raise ValidationError("Mot de passe actuel incorrect.")
        return current_password
    
    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if new_password and confirm_password:
            if new_password != confirm_password:
                raise ValidationError("Les nouveaux mots de passe ne correspondent pas.")
        
        return cleaned_data
    
    def save(self):
        self.user.set_password(self.cleaned_data['new_password'])
        self.user.save()