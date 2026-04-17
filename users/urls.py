# users/urls.py
from django.urls import path
from .views import UserListCreateView

# URL patterns for the users app.
# Mounted at /api/ in config/urls.py, so the full paths are:
#   GET/POST /api/users/  → UserListCreateView
# Note: /api/users/<uuid>/ will be added in Task 7 (UserDetailView)
urlpatterns = [
    path('users/', UserListCreateView.as_view(), name='user-list-create'),
]
