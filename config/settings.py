# config/settings.py
import os
import sys
from pathlib import Path
import dj_database_url
from dotenv import load_dotenv

# Load the .env file into os.environ so all os.environ.get() calls below can find our secrets.
# This must happen BEFORE any os.environ.get() calls.
load_dotenv()

# BASE_DIR is the absolute path to the project root (the folder containing manage.py).
# Path(__file__) = this file. .parent = config/. .parent.parent = project root.
# We use it to build other absolute paths (e.g., the SQLite database file location).
BASE_DIR = Path(__file__).resolve().parent.parent

# DEBUG=True shows detailed error pages in the browser when something crashes.
# DEBUG=True in production is a serious security risk — error pages leak code and config.
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

# SECRET_KEY is used by Django to sign cookies, session tokens, and CSRF tokens.
# If an attacker learns your SECRET_KEY, they can forge these tokens.
# NEVER hardcode this — always read it from the environment.
# SECRET_KEY is required in production. If it's missing, raise an error immediately.
# In development (DEBUG=True), we fall back to an insecure placeholder so you can run
# the server before setting up your .env file.
_secret_key = os.environ.get('SECRET_KEY')
if not _secret_key:
    if not DEBUG:
        raise ValueError(
            "SECRET_KEY must be set in production. "
            "Generate one at https://djecrety.ir/ and add it to your .env file."
        )
    _secret_key = 'django-insecure-dev-only-do-not-use-in-production'
SECRET_KEY = _secret_key

# ALLOWED_HOSTS is a security check — Django rejects requests from hosts not in this list.
# This prevents HTTP Host header attacks.
ALLOWED_HOSTS = [h.strip() for h in os.environ.get('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')]

# INSTALLED_APPS tells Django which apps and packages are active in this project.
# Order matters — Django loads them top to bottom.
INSTALLED_APPS = [
    # Django internals required by DRF (permission and content type systems)
    'django.contrib.contenttypes',
    'django.contrib.auth',
    # Django REST Framework — gives us APIView, serializers, Response, status codes
    'rest_framework',
    # Our app — where UserProfile lives
    'users',
]

# MIDDLEWARE is a list of functions that run on every request (in order) and every response (in reverse order).
# Think of it as a pipeline: request passes through each layer before reaching the view.
MIDDLEWARE = [
    # Adds HTTP security headers (like X-Content-Type-Options) to every response
    'django.middleware.security.SecurityMiddleware',
    # Handles URL normalization (e.g., appending trailing slashes)
    'django.middleware.common.CommonMiddleware',
]

# Tells Django where to find the root URL configuration file
ROOT_URLCONF = 'config.urls'

# Minimal TEMPLATES config — required by some Django internals even for API-only projects
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {'context_processors': []},
    },
]

# WSGI application — used by production servers (like Gunicorn) to serve the app
WSGI_APPLICATION = 'config.wsgi.application'

# Database configuration.
# dj_database_url.config() reads DATABASE_URL from the environment and converts it
# from a URL string like "postgresql://user:pass@host/db" into the dictionary format
# Django's DATABASES setting expects.
# If DATABASE_URL is not set (e.g., you haven't created a Supabase project yet),
# it falls back to a local SQLite file which is fine for initial development.
_db_url = os.environ.get('DATABASE_URL')
DATABASES = {
    'default': dj_database_url.config(
        default=_db_url or f'sqlite:///{BASE_DIR}/db.sqlite3',
        # conn_max_age reuses the same database connection for 600 seconds (10 minutes)
        # instead of opening a new TCP connection on every request — improves performance.
        # Only applied for real database connections — SQLite does not support persistent connections.
        conn_max_age=600 if _db_url else 0,
    )
}

# When running tests (`python manage.py test`), completely replace the database
# with an in-memory SQLite database. This means tests never require a live Supabase
# connection — tests run instantly, offline, with no network.
# ':memory:' means the database is created in RAM and destroyed when tests finish.
if 'test' in sys.argv:
    DATABASES['default'] = {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }

# Set the TEST database settings — used when running tests via `python manage.py test`.
# Django's test runner reads this automatically. The ENGINE override ensures tests
# always use in-memory SQLite regardless of what DATABASE_URL is set to.
DATABASES['default']['TEST'] = {
    'ENGINE': 'django.db.backends.sqlite3',
    'NAME': ':memory:',
}

# Tells Django what type of auto-generated primary key to use for models
# that don't explicitly define one. We use UUIDs explicitly, but this setting
# prevents Django from printing a deprecation warning.
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Django REST Framework global configuration
REST_FRAMEWORK = {
    # Only return JSON — we don't need DRF's browsable HTML API for this project
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    # Allow any request without authentication — appropriate for this learning project
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
}
