"""
Admin configuration for clients app
"""
from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Client, Participant, ClientContact, ClientInteraction

class ClientResource(resources.ModelResource):
    """Resource for importing/exporting clients"""
    
    class Meta:
        model = Client
        fields = (
            'id', 'name', 'client_type', 'contact_person', 'email', 'phone', 'mobile',
            'address_line1', 'city', 'state_province', 'registration_number', 'tax_id',
            'industry', 'employee_count', 'is_active', 'created_at'
        )
        export_order = fields

class ParticipantResource(resources.ModelResource):
    """Resource for importing/exporting participants"""
    
    class Meta:
        model = Participant
        fields = (
            'participant_id', 'first_name', 'last_name', 'email', 'phone', 'mobile',
            'company__name', 'job_title', 'department', 'city', 'state_province',
            'education_level', 'is_active', 'created_at'
        )
        export_order = fields

class ClientContactInline(admin.TabularInline):
    model = ClientContact
    extra = 0
    fields = ['name', 'position', 'email', 'phone', 'is_primary', 'is_billing']

class ClientInteractionInline(admin.TabularInline):
    model = ClientInteraction
    extra = 0
    fields = ['interaction_type', 'subject', 'contact_person', 'follow_up_date', 'is_completed']
    readonly_fields = ['created_at']

@admin.register(Client)
class ClientAdmin(ImportExportModelAdmin):
    resource_class = ClientResource
    list_display = [
        'name', 'client_type', 'contact_person', 'email', 'phone',
        'city', 'state_province', 'is_active', 'created_at'
    ]
    list_filter = ['client_type', 'is_active', 'state_province', 'industry', 'created_at']
    search_fields = ['name', 'contact_person', 'email', 'registration_number', 'tax_id']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ClientContactInline, ClientInteractionInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'client_type', 'contact_person', 'email', 'phone', 'mobile', 'website')
        }),
        ('Adresse', {
            'fields': ('address_line1', 'address_line2', 'city', 'postal_code', 'state_province', 'country')
        }),
        ('Informations commerciales', {
            'fields': ('registration_number', 'tax_id', 'industry', 'employee_count')
        }),
        ('Conditions commerciales', {
            'fields': ('payment_terms_days', 'credit_limit')
        }),
        ('Autres', {
            'fields': ('notes', 'is_active', 'created_at', 'updated_at')
        }),
    )

@admin.register(Participant)
class ParticipantAdmin(ImportExportModelAdmin):
    resource_class = ParticipantResource
    list_display = [
        'participant_id', 'first_name', 'last_name', 'email', 'phone',
        'company', 'job_title', 'city', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'gender', 'education_level', 'company', 'city', 'state_province', 'created_at']
    search_fields = ['participant_id', 'first_name', 'last_name', 'email', 'phone', 'mobile']
    readonly_fields = ['participant_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('participant_id', 'first_name', 'last_name', 'date_of_birth', 'gender', 'education_level')
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'mobile', 'address', 'city', 'state_province')
        }),
        ('Informations professionnelles', {
            'fields': ('company', 'job_title', 'department', 'experience_years')
        }),
        ('Informations médicales et urgence', {
            'fields': ('medical_conditions', 'emergency_contact_name', 'emergency_contact_phone')
        }),
        ('Autres', {
            'fields': ('notes', 'is_active', 'created_at', 'updated_at')
        }),
    )

@admin.register(ClientContact)
class ClientContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'client', 'position', 'email', 'phone', 'is_primary', 'is_billing']
    list_filter = ['is_primary', 'is_billing', 'client']
    search_fields = ['name', 'email', 'phone', 'client__name']

@admin.register(ClientInteraction)
class ClientInteractionAdmin(admin.ModelAdmin):
    list_display = ['client', 'interaction_type', 'subject', 'contact_person', 'follow_up_date', 'is_completed', 'created_at']
    list_filter = ['interaction_type', 'is_completed', 'created_at', 'follow_up_date']
    search_fields = ['client__name', 'subject', 'contact_person', 'description']
    readonly_fields = ['created_at', 'updated_at']