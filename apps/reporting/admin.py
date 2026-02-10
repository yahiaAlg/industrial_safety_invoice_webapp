"""
Admin configuration for reporting app
"""
from django.contrib import admin
from .models import ReportTemplate, ReportExecution, Dashboard, KPIDefinition, KPIValue

@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'report_type', 'is_public', 'is_scheduled', 'is_active', 'created_by']
    list_filter = ['report_type', 'is_public', 'is_scheduled', 'is_active']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'description', 'report_type')
        }),
        ('Configuration', {
            'fields': ('data_sources', 'filters', 'grouping', 'calculations')
        }),
        ('Accès', {
            'fields': ('is_public', 'allowed_roles')
        }),
        ('Planification', {
            'fields': ('is_scheduled', 'schedule_frequency')
        }),
        ('Statut', {
            'fields': ('is_active', 'created_by')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(ReportExecution)
class ReportExecutionAdmin(admin.ModelAdmin):
    list_display = ['template', 'executed_by', 'start_time', 'end_time', 'status', 'output_format']
    list_filter = ['status', 'output_format', 'start_time']
    search_fields = ['template__name', 'executed_by__username']
    readonly_fields = ['start_time', 'end_time', 'duration', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Exécution', {
            'fields': ('template', 'executed_by', 'start_time', 'end_time', 'duration', 'status')
        }),
        ('Paramètres', {
            'fields': ('parameters',)
        }),
        ('Résultats', {
            'fields': ('result_data', 'error_message')
        }),
        ('Sortie', {
            'fields': ('output_format', 'output_file')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def duration(self, obj):
        return obj.duration
    duration.short_description = 'Durée'

@admin.register(Dashboard)
class DashboardAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'is_shared', 'auto_refresh', 'is_active']
    list_filter = ['is_shared', 'auto_refresh', 'is_active']
    search_fields = ['name', 'description', 'owner__username']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'description', 'owner')
        }),
        ('Configuration', {
            'fields': ('layout', 'widgets')
        }),
        ('Partage', {
            'fields': ('is_shared', 'shared_with_roles')
        }),
        ('Actualisation', {
            'fields': ('auto_refresh', 'refresh_interval')
        }),
        ('Statut', {
            'fields': ('is_active',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(KPIDefinition)
class KPIDefinitionAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'format_type', 'target_value', 'update_frequency', 'is_active']
    list_filter = ['category', 'format_type', 'update_frequency', 'is_active']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'description', 'category')
        }),
        ('Calcul', {
            'fields': ('calculation_method', 'data_sources', 'formula')
        }),
        ('Affichage', {
            'fields': ('unit', 'format_type')
        }),
        ('Seuils', {
            'fields': ('target_value', 'warning_threshold', 'critical_threshold')
        }),
        ('Configuration', {
            'fields': ('update_frequency', 'is_active', 'created_by')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(KPIValue)
class KPIValueAdmin(admin.ModelAdmin):
    list_display = ['kpi', 'value', 'period_start', 'period_end', 'status']
    list_filter = ['status', 'kpi__category', 'period_end']
    search_fields = ['kpi__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('KPI et valeur', {
            'fields': ('kpi', 'value', 'status')
        }),
        ('Période', {
            'fields': ('period_start', 'period_end')
        }),
        ('Contexte', {
            'fields': ('context',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )