# users/urls.py
from django.urls import path
from .views import UserListCreateView, UserDetailView

# URL patterns for the users app.
# Mounted at /api/ in config/urls.py, so full paths are:
#   GET/POST /api/users/           → UserListCreateView
#   GET/PUT/PATCH/DELETE /api/users/<uuid:pk>/  → UserDetailView
urlpatterns = [
    path('users/', UserListCreateView.as_view(), name='user-list-create'),
    # <uuid:pk> — Django's built-in UUID URL converter.
    # It only matches strings that look like a valid UUID.
    # Requests to /api/users/not-a-uuid/ automatically get a 404.
    path('users/<uuid:pk>/', UserDetailView.as_view(), name='user-detail'),
]
