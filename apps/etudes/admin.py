"""
Admin configuration for études app
"""
from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (
    StudyType, StudyProject, ProjectPhase, Deliverable, 
    ProjectExpense, ProjectTeam, ProjectMilestone
)

class StudyTypeResource(resources.ModelResource):
    """Resource for importing/exporting study types"""
    
    class Meta:
        model = StudyType
        fields = ('id', 'name', 'description', 'typical_duration_days', 'base_price', 'is_active')
        export_order = fields

class StudyProjectResource(resources.ModelResource):
    """Resource for importing/exporting study projects"""
    
    class Meta:
        model = StudyProject
        fields = (
            'reference', 'title', 'client__name', 'study_type__name', 'status',
            'start_date', 'planned_end_date', 'actual_end_date', 'project_manager__user__last_name',
            'estimated_budget', 'actual_cost', 'priority', 'created_at'
        )
        export_order = fields

class ProjectPhaseInline(admin.TabularInline):
    model = ProjectPhase
    extra = 0
    fields = ['order', 'name', 'planned_start_date', 'planned_end_date', 'assigned_engineer', 'status']
    readonly_fields = ['actual_start_date', 'actual_end_date']

class ProjectTeamInline(admin.TabularInline):
    model = ProjectTeam
    extra = 0
    fields = ['engineer', 'role', 'start_date', 'end_date', 'allocation_percentage', 'is_active']

class ProjectExpenseInline(admin.TabularInline):
    model = ProjectExpense
    extra = 0
    fields = ['description', 'category', 'amount', 'expense_date', 'is_approved']
    readonly_fields = ['approved_by', 'approved_date']

class ProjectMilestoneInline(admin.TabularInline):
    model = ProjectMilestone
    extra = 0
    fields = ['name', 'planned_date', 'actual_date', 'is_critical', 'is_completed']

@admin.register(StudyType)
class StudyTypeAdmin(ImportExportModelAdmin):
    resource_class = StudyTypeResource
    list_display = ['name', 'typical_duration_days', 'base_price', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']

@admin.register(StudyProject)
class StudyProjectAdmin(ImportExportModelAdmin):
    resource_class = StudyProjectResource
    list_display = [
        'reference', 'title', 'client', 'study_type', 'status', 
        'start_date', 'planned_end_date', 'project_manager', 'priority'
    ]
    list_filter = ['status', 'priority', 'study_type', 'confidentiality_level', 'created_at']
    search_fields = ['reference', 'title', 'client__name', 'site_location']
    readonly_fields = ['reference', 'created_at', 'updated_at']
    inlines = [ProjectPhaseInline, ProjectTeamInline, ProjectExpenseInline, ProjectMilestoneInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('reference', 'title', 'client', 'study_type')
        }),
        ('Description', {
            'fields': ('description', 'objectives', 'scope', 'site_location')
        }),
        ('Planification', {
            'fields': ('start_date', 'planned_end_date', 'actual_end_date', 'project_manager')
        }),
        ('Budget', {
            'fields': ('estimated_budget', 'actual_cost')
        }),
        ('Classification', {
            'fields': ('status', 'priority', 'confidentiality_level')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(ProjectPhase)
class ProjectPhaseAdmin(admin.ModelAdmin):
    list_display = [
        'project', 'order', 'name', 'planned_start_date', 'planned_end_date',
        'assigned_engineer', 'status', 'is_billable'
    ]
    list_filter = ['status', 'is_billable', 'project__study_type']
    search_fields = ['name', 'project__title', 'project__reference']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Deliverable)
class DeliverableAdmin(admin.ModelAdmin):
    list_display = [
        'phase', 'name', 'type', 'version', 'status', 
        'due_date', 'submitted_date', 'approved_date'
    ]
    list_filter = ['status', 'type', 'phase__project__study_type']
    search_fields = ['name', 'phase__name', 'phase__project__title']
    readonly_fields = ['submitted_date', 'approved_date', 'created_at', 'updated_at']

@admin.register(ProjectExpense)
class ProjectExpenseAdmin(admin.ModelAdmin):
    list_display = [
        'project', 'description', 'category', 'amount', 
        'expense_date', 'is_approved', 'approved_by'
    ]
    list_filter = ['category', 'is_approved', 'expense_date']
    search_fields = ['description', 'project__title', 'project__reference']
    readonly_fields = ['approved_date', 'created_at', 'updated_at']

@admin.register(ProjectTeam)
class ProjectTeamAdmin(admin.ModelAdmin):
    list_display = [
        'project', 'engineer', 'role', 'start_date', 'end_date',
        'allocation_percentage', 'is_active'
    ]
    list_filter = ['role', 'is_active', 'start_date']
    search_fields = ['project__title', 'engineer__user__last_name']

@admin.register(ProjectMilestone)
class ProjectMilestoneAdmin(admin.ModelAdmin):
    list_display = [
        'project', 'name', 'planned_date', 'actual_date',
        'is_critical', 'is_completed'
    ]
    list_filter = ['is_critical', 'is_completed', 'planned_date']
    search_fields = ['name', 'project__title']