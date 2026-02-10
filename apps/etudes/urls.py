"""
URLs for études (industrial safety studies) management
"""
from django.urls import path
from . import views

app_name = 'etudes'

urlpatterns = [
    # Study types
    path('types/', views.study_type_list_view, name='study_type_list'),
    path('types/create/', views.study_type_create_view, name='study_type_create'),
    path('types/<int:type_id>/', views.study_type_detail_view, name='study_type_detail'),
    path('types/<int:type_id>/edit/', views.study_type_edit_view, name='study_type_edit'),
    path('types/<int:type_id>/toggle-active/', views.study_type_toggle_active_view, name='study_type_toggle_active'),
    
    # Projects
    path('', views.project_list_view, name='project_list'),
    path('create/', views.project_create_view, name='project_create'),
    path('<int:project_id>/', views.project_detail_view, name='project_detail'),
    path('<int:project_id>/edit/', views.project_edit_view, name='project_edit'),
    path('<int:project_id>/delete/', views.project_delete_view, name='project_delete'),
    
    # Project phases
    path('<int:project_id>/phases/add/', views.project_phase_add_view, name='project_phase_add'),
    path('phases/<int:phase_id>/', views.project_phase_detail_view, name='project_phase_detail'),
    path('phases/<int:phase_id>/edit/', views.project_phase_edit_view, name='project_phase_edit'),
    path('phases/<int:phase_id>/delete/', views.project_phase_delete_view, name='project_phase_delete'),
    path('phases/<int:phase_id>/start/', views.project_phase_start_view, name='project_phase_start'),
    path('phases/<int:phase_id>/complete/', views.project_phase_complete_view, name='project_phase_complete'),
    
    # Deliverables
    path('phases/<int:phase_id>/deliverables/add/', views.deliverable_add_view, name='deliverable_add'),
    path('deliverables/<int:deliverable_id>/', views.deliverable_detail_view, name='deliverable_detail'),
    path('deliverables/<int:deliverable_id>/edit/', views.deliverable_edit_view, name='deliverable_edit'),
    path('deliverables/<int:deliverable_id>/delete/', views.deliverable_delete_view, name='deliverable_delete'),
    path('deliverables/<int:deliverable_id>/submit/', views.deliverable_submit_view, name='deliverable_submit'),
    path('deliverables/<int:deliverable_id>/approve/', views.deliverable_approve_view, name='deliverable_approve'),
    path('deliverables/<int:deliverable_id>/reject/', views.deliverable_reject_view, name='deliverable_reject'),
    
    # Project expenses
    path('<int:project_id>/expenses/add/', views.project_expense_add_view, name='project_expense_add'),
    path('expenses/<int:expense_id>/edit/', views.project_expense_edit_view, name='project_expense_edit'),
    path('expenses/<int:expense_id>/delete/', views.project_expense_delete_view, name='project_expense_delete'),
    path('expenses/<int:expense_id>/approve/', views.project_expense_approve_view, name='project_expense_approve'),
    
    # Project team
    path('<int:project_id>/team/add/', views.project_team_add_view, name='project_team_add'),
    path('team/<int:team_id>/edit/', views.project_team_edit_view, name='project_team_edit'),
    path('team/<int:team_id>/remove/', views.project_team_remove_view, name='project_team_remove'),
    
    # Project milestones
    path('<int:project_id>/milestones/add/', views.project_milestone_add_view, name='project_milestone_add'),
    path('milestones/<int:milestone_id>/edit/', views.project_milestone_edit_view, name='project_milestone_edit'),
    path('milestones/<int:milestone_id>/delete/', views.project_milestone_delete_view, name='project_milestone_delete'),
    path('milestones/<int:milestone_id>/complete/', views.project_milestone_complete_view, name='project_milestone_complete'),
    
    # AJAX endpoints
    path('api/projects/search/', views.project_search_api, name='project_search_api'),
    path('api/engineers/availability/', views.engineer_availability_api, name='engineer_availability_api'),
]