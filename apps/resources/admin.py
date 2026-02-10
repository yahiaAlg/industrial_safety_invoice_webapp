"""
Admin configuration for resources app
"""
from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Trainer, Engineer, Equipment, EquipmentMaintenance, ResourceAllocation

class TrainerResource(resources.ModelResource):
    """Resource for importing/exporting trainers"""
    
    class Meta:
        model = Trainer
        fields = (
            'employee_id', 'user__first_name', 'user__last_name', 'user__email',
            'specializations', 'experience_years', 'hourly_rate', 'daily_rate',
            'is_active', 'is_external', 'max_sessions_per_month'
        )
        export_order = fields

class EngineerResource(resources.ModelResource):
    """Resource for importing/exporting engineers"""
    
    class Meta:
        model = Engineer
        fields = (
            'employee_id', 'user__first_name', 'user__last_name', 'user__email',
            'specializations', 'engineering_degree', 'experience_years',
            'hourly_rate', 'daily_rate', 'is_active', 'is_external', 'max_projects'
        )
        export_order = fields

class EquipmentResource(resources.ModelResource):
    """Resource for importing/exporting equipment"""
    
    class Meta:
        model = Equipment
        fields = (
            'name', 'equipment_type', 'serial_number', 'model', 'manufacturer',
            'purchase_date', 'purchase_price', 'current_value', 'status',
            'location', 'is_active'
        )
        export_order = fields

class EquipmentMaintenanceInline(admin.TabularInline):
    model = EquipmentMaintenance
    extra = 0
    fields = ['maintenance_date', 'maintenance_type', 'performed_by', 'cost', 'next_maintenance_date']
    readonly_fields = ['created_at']

@admin.register(Trainer)
class TrainerAdmin(ImportExportModelAdmin):
    resource_class = TrainerResource
    list_display = [
        'employee_id', 'full_name', 'specializations', 'experience_years',
        'hourly_rate', 'is_external', 'is_active'
    ]
    list_filter = ['is_active', 'is_external', 'experience_years']
    search_fields = ['employee_id', 'user__first_name', 'user__last_name', 'specializations']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations professionnelles', {
            'fields': ('employee_id', 'specializations', 'certifications', 'experience_years')
        }),
        ('Contact', {
            'fields': ('phone', 'mobile', 'emergency_contact', 'emergency_phone')
        }),
        ('Tarification', {
            'fields': ('hourly_rate', 'daily_rate')
        }),
        ('Disponibilité', {
            'fields': ('is_active', 'is_external', 'max_sessions_per_month')
        }),
        ('Informations complémentaires', {
            'fields': ('bio', 'photo', 'notes')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Nom complet'

@admin.register(Engineer)
class EngineerAdmin(ImportExportModelAdmin):
    resource_class = EngineerResource
    list_display = [
        'employee_id', 'full_name', 'engineering_degree', 'specializations',
        'experience_years', 'hourly_rate', 'is_external', 'is_active'
    ]
    list_filter = ['is_active', 'is_external', 'experience_years']
    search_fields = ['employee_id', 'user__first_name', 'user__last_name', 'specializations', 'engineering_degree']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations professionnelles', {
            'fields': ('employee_id', 'engineering_degree', 'professional_license', 'specializations', 'certifications', 'experience_years')
        }),
        ('Contact', {
            'fields': ('phone', 'mobile', 'emergency_contact', 'emergency_phone')
        }),
        ('Tarification', {
            'fields': ('hourly_rate', 'daily_rate')
        }),
        ('Disponibilité', {
            'fields': ('is_active', 'is_external', 'max_projects')
        }),
        ('Informations complémentaires', {
            'fields': ('bio', 'photo', 'notes')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Nom complet'

@admin.register(Equipment)
class EquipmentAdmin(ImportExportModelAdmin):
    resource_class = EquipmentResource
    list_display = [
        'name', 'equipment_type', 'serial_number', 'model', 'status',
        'location', 'needs_maintenance', 'is_active'
    ]
    list_filter = ['equipment_type', 'status', 'is_active', 'purchase_date']
    search_fields = ['name', 'serial_number', 'model', 'manufacturer']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [EquipmentMaintenanceInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'equipment_type', 'serial_number', 'model', 'manufacturer')
        }),
        ('Description', {
            'fields': ('description', 'specifications')
        }),
        ('Informations financières', {
            'fields': ('purchase_date', 'purchase_price', 'current_value')
        }),
        ('Statut et localisation', {
            'fields': ('status', 'location', 'responsible_person', 'is_active')
        }),
        ('Maintenance', {
            'fields': ('last_maintenance_date', 'next_maintenance_date', 'maintenance_notes')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def needs_maintenance(self, obj):
        return obj.needs_maintenance
    needs_maintenance.boolean = True
    needs_maintenance.short_description = 'Maintenance requise'

@admin.register(EquipmentMaintenance)
class EquipmentMaintenanceAdmin(admin.ModelAdmin):
    list_display = [
        'equipment', 'maintenance_type', 'maintenance_date', 'performed_by',
        'cost', 'next_maintenance_date'
    ]
    list_filter = ['maintenance_type', 'maintenance_date']
    search_fields = ['equipment__name', 'performed_by', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('equipment', 'maintenance_type', 'maintenance_date', 'performed_by')
        }),
        ('Description des travaux', {
            'fields': ('description', 'parts_replaced')
        }),
        ('Coût et fournisseur', {
            'fields': ('cost', 'supplier')
        }),
        ('Planification', {
            'fields': ('next_maintenance_date',)
        }),
        ('Documentation', {
            'fields': ('receipt', 'notes')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(ResourceAllocation)
class ResourceAllocationAdmin(admin.ModelAdmin):
    list_display = [
        'resource_name', 'service_name', 'start_date', 'end_date',
        'allocation_percentage', 'status'
    ]
    list_filter = ['resource_type', 'status', 'start_date']
    search_fields = ['trainer__user__last_name', 'engineer__user__last_name', 'equipment__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Type de ressource', {
            'fields': ('resource_type',)
        }),
        ('Ressource', {
            'fields': ('trainer', 'engineer', 'equipment')
        }),
        ('Allocation', {
            'fields': ('start_date', 'end_date', 'allocation_percentage', 'status')
        }),
        ('Service', {
            'fields': ('formation_session', 'etude_project')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def resource_name(self, obj):
        return obj.resource_name
    resource_name.short_description = 'Ressource'
    
    def service_name(self, obj):
        return obj.service_name
    service_name.short_description = 'Service'