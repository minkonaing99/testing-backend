# config/urls.py
from django.urls import path, include

# This is the root URL configuration — every incoming request starts here.
# Django reads this list top-to-bottom and uses the first match.
urlpatterns = [
    # Any URL starting with 'api/' is forwarded to the users app's URL config.
    # include() keeps each app's URLs self-contained — the users app doesn't need
    # to know it's mounted at /api/.
    path('api/', include('users.urls')),
]
