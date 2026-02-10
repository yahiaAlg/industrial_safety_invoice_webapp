"""
WSGI config for industrial_safety project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'industrial_safety.settings')
application = get_wsgi_application()