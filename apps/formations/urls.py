"""
URLs for formations management
"""
from django.urls import path
from . import views

app_name = 'formations'

urlpatterns = [
    # Formation catalog
    path('', views.formation_list_view, name='formation_list'),
    path('create/', views.formation_create_view, name='formation_create'),
    path('<int:formation_id>/', views.formation_detail_view, name='formation_detail'),
    path('<int:formation_id>/edit/', views.formation_edit_view, name='formation_edit'),
    path('<int:formation_id>/toggle-active/', views.formation_toggle_active_view, name='formation_toggle_active'),
    
    # Sessions
    path('sessions/', views.session_list_view, name='session_list'),
    path('sessions/create/', views.session_create_view, name='session_create'),
    path('sessions/<int:session_id>/', views.session_detail_view, name='session_detail'),
    path('sessions/<int:session_id>/edit/', views.session_edit_view, name='session_edit'),
    path('sessions/<int:session_id>/cancel/', views.session_cancel_view, name='session_cancel'),
    path('sessions/<int:session_id>/start/', views.session_start_view, name='session_start'),
    path('sessions/<int:session_id>/complete/', views.session_complete_view, name='session_complete'),
    
    # Enrollments
    path('sessions/<int:session_id>/enroll/', views.enrollment_create_view, name='enrollment_create'),
    path('enrollments/<int:enrollment_id>/edit/', views.enrollment_edit_view, name='enrollment_edit'),
    path('enrollments/<int:enrollment_id>/delete/', views.enrollment_delete_view, name='enrollment_delete'),
    path('sessions/<int:session_id>/attendance/', views.session_attendance_view, name='session_attendance'),
    
    # Certificates
    path('enrollments/<int:enrollment_id>/certificate/', views.certificate_view, name='certificate_view'),
    path('enrollments/<int:enrollment_id>/certificate/print/', views.certificate_print_view, name='certificate_print'),
    path('sessions/<int:session_id>/certificates/bulk/', views.certificates_bulk_view, name='certificates_bulk'),
    
    # Training rooms
    path('rooms/', views.room_list_view, name='room_list'),
    path('rooms/create/', views.room_create_view, name='room_create'),
    path('rooms/<int:room_id>/', views.room_detail_view, name='room_detail'),
    path('rooms/<int:room_id>/edit/', views.room_edit_view, name='room_edit'),
    path('rooms/<int:room_id>/calendar/', views.room_calendar_view, name='room_calendar'),
    
    # Session materials
    path('sessions/<int:session_id>/materials/add/', views.session_material_add_view, name='session_material_add'),
    path('materials/<int:material_id>/edit/', views.session_material_edit_view, name='session_material_edit'),
    path('materials/<int:material_id>/delete/', views.session_material_delete_view, name='session_material_delete'),
    
    # AJAX endpoints
    path('api/sessions/availability/', views.session_availability_api, name='session_availability_api'),
    path('api/formations/search/', views.formation_search_api, name='formation_search_api'),
]