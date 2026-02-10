"""
Core app URLs - includes dashboard and main navigation
"""
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('search/', views.global_search_view, name='global_search'),
    path('notifications/', views.notifications_view, name='notifications'),
]