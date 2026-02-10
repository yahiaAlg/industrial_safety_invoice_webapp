"""
URLs for resource management
"""
from django.urls import path
from . import views

app_name = 'resources'

urlpatterns = [
    # Resource dashboard
    path('', views.resource_dashboard_view, name='dashboard'),
    
    # Trainers
    path('trainers/', views.trainer_list_view, name='trainer_list'),
    path('trainers/create/', views.trainer_create_view, name='trainer_create'),
    path('trainers/<int:trainer_id>/', views.trainer_detail_view, name='trainer_detail'),
    path('trainers/<int:trainer_id>/edit/', views.trainer_edit_view, name='trainer_edit'),
    path('trainers/<int:trainer_id>/toggle-active/', views.trainer_toggle_active_view, name='trainer_toggle_active'),
    path('trainers/<int:trainer_id>/schedule/', views.trainer_schedule_view, name='trainer_schedule'),
    
    # Engineers
    path('engineers/', views.engineer_list_view, name='engineer_list'),
    path('engineers/create/', views.engineer_create_view, name='engineer_create'),
    path('engineers/<int:engineer_id>/', views.engineer_detail_view, name='engineer_detail'),
    path('engineers/<int:engineer_id>/edit/', views.engineer_edit_view, name='engineer_edit'),
    path('engineers/<int:engineer_id>/toggle-active/', views.engineer_toggle_active_view, name='engineer_toggle_active'),
    path('engineers/<int:engineer_id>/workload/', views.engineer_workload_view, name='engineer_workload'),
    
    # Equipment
    path('equipment/', views.equipment_list_view, name='equipment_list'),
    path('equipment/create/', views.equipment_create_view, name='equipment_create'),
    path('equipment/<int:equipment_id>/', views.equipment_detail_view, name='equipment_detail'),
    path('equipment/<int:equipment_id>/edit/', views.equipment_edit_view, name='equipment_edit'),
    path('equipment/<int:equipment_id>/toggle-active/', views.equipment_toggle_active_view, name='equipment_toggle_active'),
    
    # Equipment maintenance
    path('equipment/<int:equipment_id>/maintenance/add/', views.equipment_maintenance_add_view, name='equipment_maintenance_add'),
    path('maintenance/<int:maintenance_id>/', views.equipment_maintenance_detail_view, name='equipment_maintenance_detail'),
    path('maintenance/<int:maintenance_id>/edit/', views.equipment_maintenance_edit_view, name='equipment_maintenance_edit'),
    path('maintenance/<int:maintenance_id>/delete/', views.equipment_maintenance_delete_view, name='equipment_maintenance_delete'),
    path('maintenance/', views.maintenance_list_view, name='maintenance_list'),
    
    # Resource allocation
    path('allocations/', views.resource_allocation_list_view, name='resource_allocation_list'),
    path('allocations/create/', views.resource_allocation_create_view, name='resource_allocation_create'),
    path('allocations/<int:allocation_id>/', views.resource_allocation_detail_view, name='resource_allocation_detail'),
    path('allocations/<int:allocation_id>/edit/', views.resource_allocation_edit_view, name='resource_allocation_edit'),
    path('allocations/<int:allocation_id>/delete/', views.resource_allocation_delete_view, name='resource_allocation_delete'),
    
    # AJAX endpoints
    path('api/trainers/availability/', views.trainer_availability_api, name='trainer_availability_api'),
    path('api/engineers/availability/', views.engineer_availability_api, name='engineer_availability_api'),
    path('api/equipment/availability/', views.equipment_availability_api, name='equipment_availability_api'),
    path('api/resources/search/', views.resource_search_api, name='resource_search_api'),
]