#!/usr/bin/env python
"""Django's command-line utility for administrative tasks.
Run this file to execute management commands like:
  python manage.py runserver     — start the development server
  python manage.py migrate       — apply database migrations
  python manage.py makemigrations — generate new migration files
  python manage.py test          — run all tests
"""
import os
import sys


def main():
    # Tell Django which settings file to use before anything else runs
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Make sure your virtual environment is "
            "activated and you've run: pip install -r requirements.txt"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
