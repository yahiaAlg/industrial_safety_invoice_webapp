"""
Admin configuration for formations app
"""
from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (
    FormationCategory, Formation, TrainingRoom, Session, 
    Enrollment, SessionMaterial, SessionEquipment
)

class FormationResource(resources.ModelResource):
    """Resource for importing/exporting formations"""
    
    class Meta:
        model = Formation
        fields = (
            'id', 'name', 'code', 'category__name', 'duration_days', 'duration_hours',
            'max_participants', 'min_participants', 'price_per_participant',
            'certification_type', 'is_active', 'created_at'
        )
        export_order = fields

class SessionResource(resources.ModelResource):
    """Resource for importing/exporting sessions"""
    
    class Meta:
        model = Session
        fields = (
            'reference', 'formation__name', 'formation__code', 'start_date', 'end_date',
            'trainer__user__first_name', 'trainer__user__last_name', 'room__name',
            'status', 'created_at'
        )
        export_order = fields

class EnrollmentResource(resources.ModelResource):
    """Resource for importing/exporting enrollments"""
    
    class Meta:
        model = Enrollment
        fields = (
            'session__reference', 'participant__participant_id', 'participant__first_name',
            'participant__last_name', 'participant__email', 'status', 'final_score',
            'certificate_number', 'enrollment_date'
        )
        export_order = fields

class SessionMaterialInline(admin.TabularInline):
    model = SessionMaterial
    extra = 0
    fields = ['name', 'description', 'file', 'url', 'is_required']

class SessionEquipmentInline(admin.TabularInline):
    model = SessionEquipment
    extra = 0
    fields = ['equipment', 'quantity', 'notes']

class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 0
    fields = ['participant', 'status', 'final_score', 'certificate_issued']
    readonly_fields = ['certificate_number', 'certificate_date']

@admin.register(FormationCategory)
class FormationCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']

@admin.register(Formation)
class FormationAdmin(ImportExportModelAdmin):
    resource_class = FormationResource
    list_display = [
        'code', 'name', 'category', 'duration_days', 'max_participants',
        'price_per_participant', 'certification_type', 'is_active', 'created_at'
    ]
    list_filter = ['category', 'certification_type', 'is_active', 'created_at']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'code', 'category', 'description', 'objectives')
        }),
        ('Public et prérequis', {
            'fields': ('target_audience', 'prerequisites')
        }),
        ('Durée et capacité', {
            'fields': ('duration_days', 'duration_hours', 'min_participants', 'max_participants')
        }),
        ('Tarification', {
            'fields': ('price_per_participant', 'group_price')
        }),
        ('Programme et supports', {
            'fields': ('program_outline', 'materials_included', 'equipment_required')
        }),
        ('Certification', {
            'fields': ('certification_type', 'certification_validity_years')
        }),
        ('Statut', {
            'fields': ('is_active', 'is_public', 'created_at', 'updated_at')
        }),
    )

@admin.register(TrainingRoom)
class TrainingRoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'capacity', 'daily_rate', 'is_active']
    list_filter = ['is_active', 'location']
    search_fields = ['name', 'location']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Session)
class SessionAdmin(ImportExportModelAdmin):
    resource_class = SessionResource
    list_display = [
        'reference', 'formation', 'start_date', 'end_date', 'trainer',
        'room', 'status', 'enrolled_count', 'created_at'
    ]
    list_filter = ['status', 'formation__category', 'trainer', 'room', 'start_date']
    search_fields = ['reference', 'formation__name', 'formation__code']
    readonly_fields = ['reference', 'created_at', 'updated_at']
    inlines = [EnrollmentInline, SessionMaterialInline, SessionEquipmentInline]
    
    fieldsets = (
        ('Formation et référence', {
            'fields': ('reference', 'formation')
        }),
        ('Planification', {
            'fields': ('start_date', 'end_date', 'start_time', 'end_time')
        }),
        ('Ressources', {
            'fields': ('trainer', 'room')
        }),
        ('Tarification', {
            'fields': ('price_per_participant', 'group_price')
        }),
        ('Statut et notes', {
            'fields': ('status', 'notes', 'special_requirements')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def enrolled_count(self, obj):
        return obj.enrolled_count
    enrolled_count.short_description = 'Inscrits'

@admin.register(Enrollment)
class EnrollmentAdmin(ImportExportModelAdmin):
    resource_class = EnrollmentResource
    list_display = [
        'participant', 'session', 'status', 'final_score',
        'certificate_issued', 'enrollment_date'
    ]
    list_filter = ['status', 'certificate_issued', 'session__formation', 'enrollment_date']
    search_fields = [
        'participant__first_name', 'participant__last_name', 'participant__email',
        'session__reference', 'certificate_number'
    ]
    readonly_fields = ['certificate_number', 'certificate_date', 'enrollment_date', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Inscription', {
            'fields': ('session', 'participant', 'enrollment_date', 'status')
        }),
        ('Tarification', {
            'fields': ('price_paid',)
        }),
        ('Évaluation', {
            'fields': ('attendance_percentage', 'final_score')
        }),
        ('Certification', {
            'fields': ('certificate_issued', 'certificate_number', 'certificate_date')
        }),
        ('Informations complémentaires', {
            'fields': ('special_needs', 'notes')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at')
        }),
    )

@admin.register(SessionMaterial)
class SessionMaterialAdmin(admin.ModelAdmin):
    list_display = ['session', 'name', 'is_required', 'created_at']
    list_filter = ['is_required', 'session__formation', 'created_at']
    search_fields = ['name', 'session__reference', 'description']

@admin.register(SessionEquipment)
class SessionEquipmentAdmin(admin.ModelAdmin):
    list_display = ['session', 'equipment', 'quantity', 'created_at']
    list_filter = ['equipment', 'session__formation', 'created_at']
    search_fields = ['session__reference', 'equipment__name']