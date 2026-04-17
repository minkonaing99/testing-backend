# config/wsgi.py
import os
from django.core.wsgi import get_wsgi_application

# WSGI (Web Server Gateway Interface) is the standard protocol for Python web apps.
# Production servers like Gunicorn call `application` to handle each HTTP request.
# For development, `manage.py runserver` uses this too.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# This object is what the WSGI server actually calls
application = get_wsgi_application()
