"""
URLs for client and participant management
"""
from django.urls import path
from . import views

app_name = 'clients'

urlpatterns = [
    # Client management
    path('', views.client_list_view, name='client_list'),
    path('create/', views.client_create_view, name='client_create'),
    path('<int:client_id>/', views.client_detail_view, name='client_detail'),
    path('<int:client_id>/edit/', views.client_edit_view, name='client_edit'),
    path('<int:client_id>/toggle-active/', views.client_toggle_active_view, name='client_toggle_active'),
    
    # Client contacts
    path('<int:client_id>/contacts/add/', views.client_contact_add_view, name='client_contact_add'),
    path('contacts/<int:contact_id>/edit/', views.client_contact_edit_view, name='client_contact_edit'),
    path('contacts/<int:contact_id>/delete/', views.client_contact_delete_view, name='client_contact_delete'),
    
    # Client interactions
    path('<int:client_id>/interactions/add/', views.client_interaction_add_view, name='client_interaction_add'),
    path('interactions/<int:interaction_id>/edit/', views.client_interaction_edit_view, name='client_interaction_edit'),
    path('interactions/<int:interaction_id>/delete/', views.client_interaction_delete_view, name='client_interaction_delete'),
    
    # Participant management
    path('participants/', views.participant_list_view, name='participant_list'),
    path('participants/create/', views.participant_create_view, name='participant_create'),
    path('participants/<int:participant_id>/', views.participant_detail_view, name='participant_detail'),
    path('participants/<int:participant_id>/edit/', views.participant_edit_view, name='participant_edit'),
    path('participants/<int:participant_id>/toggle-active/', views.participant_toggle_active_view, name='participant_toggle_active'),
    
    # AJAX endpoints
    path('api/participants/search/', views.participant_search_api, name='participant_search_api'),
    path('api/clients/search/', views.client_search_api, name='client_search_api'),
]