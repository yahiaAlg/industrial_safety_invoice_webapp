"""
Main URL configuration for Industrial Safety Institute Management System
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('clients/', include('apps.clients.urls')),
    path('formations/', include('apps.formations.urls')),
    path('etudes/', include('apps.etudes.urls')),
    path('financial/', include('apps.financial.urls')),
    path('resources/', include('apps.resources.urls')),
    path('reporting/', include('apps.reporting.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Customize admin site
admin.site.site_header = "Institut de Sécurité Industrielle - Administration"
admin.site.site_title = "ISI Admin"
admin.site.index_title = "Panneau d'administration"