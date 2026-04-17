# users/views.py
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import UserProfile
from .serializers import UserProfileSerializer


# APIView is DRF's base class for class-based views.
# We subclass it and define a method for each HTTP verb we want to handle.
# If a client sends a method we haven't defined (e.g., OPTIONS), DRF handles it automatically.
class UserListCreateView(APIView):
    """
    GET  /api/users/  — list all users
    POST /api/users/  — create a new user
    """

    def get(self, request):
        # UserProfile.objects.all() returns a QuerySet — a lazy database query.
        # Django doesn't actually hit the database until the QuerySet is evaluated
        # (which happens when the serializer iterates over it).
        users = UserProfile.objects.all()

        # many=True tells the serializer to handle a list of objects, not just one.
        # Without many=True, the serializer would expect a single UserProfile instance.
        serializer = UserProfileSerializer(users, many=True)

        # serializer.data is a Python list of dicts.
        # Response() converts it to a JSON string, sets Content-Type: application/json,
        # and wraps it in an HTTP 200 response.
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        # request.data is the parsed request body.
        # DRF automatically parses JSON into a Python dict when Content-Type is application/json.
        serializer = UserProfileSerializer(data=request.data)

        # is_valid() runs the full validation pipeline:
        #   1. Field type checking (is this actually a date? an email? a number?)
        #   2. Model-level constraints (unique fields)
        #   3. Our custom validate_<fieldname> methods
        # raise_exception=True means: if validation fails, immediately return a 400 response
        # with the errors dict — no extra code needed on our part.
        serializer.is_valid(raise_exception=True)

        # .save() calls UserProfile.objects.create(**validated_data) under the hood,
        # which INSERTs a new row into the users_userprofile table.
        serializer.save()

        # 201 Created (not 200 OK) is the semantically correct status when a resource is created.
        # The response body contains the full serialized representation of the new user,
        # including the auto-generated id, created_at, and updated_at.
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# --- ADD TO BOTTOM OF users/views.py ---

class UserDetailView(APIView):
    """
    GET    /api/users/<uuid>/  — get one user
    PUT    /api/users/<uuid>/  — full update (all required fields must be sent)
    PATCH  /api/users/<uuid>/  — partial update (only send fields you want to change)
    DELETE /api/users/<uuid>/  — delete the user
    """

    def get(self, request, pk):
        # get_object_or_404 is a Django shortcut that:
        # 1. Tries to fetch UserProfile with pk=pk
        # 2. If found: returns the object
        # 3. If not found: returns an HTTP 404 response (no try/except needed)
        user = get_object_or_404(UserProfile, pk=pk)
        serializer = UserProfileSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        user = get_object_or_404(UserProfile, pk=pk)
        # We pass the existing object (user) AND new data (request.data).
        # partial=False means ALL required fields must be present in request.data.
        # If any required field is missing, DRF returns 400.
        # This is a "full replacement" — every field gets the value from the request.
        serializer = UserProfileSerializer(user, data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        # .save() here calls user.save() (UPDATE), not UserProfile.objects.create() (INSERT)
        # because we passed an existing instance to the serializer
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        user = get_object_or_404(UserProfile, pk=pk)
        # partial=True means only the fields included in request.data will be updated.
        # Fields not in request.data keep their existing values.
        # This allows updating a single field without sending the entire object.
        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        user = get_object_or_404(UserProfile, pk=pk)
        # .delete() sends a DELETE SQL statement to remove this row from the database
        user.delete()
        # 204 No Content — success, but there's nothing to return in the body.
        # (The user no longer exists, so there's no data to show.)
        return Response(status=status.HTTP_204_NO_CONTENT)
