# users/serializers.py
import re
from rest_framework import serializers
from .models import UserProfile


# A serializer has two jobs:
# 1. OUTPUT: Convert a UserProfile object into a Python dict → then to JSON (for GET responses)
# 2. INPUT: Validate incoming JSON and convert it into a UserProfile object (for POST/PUT/PATCH)
class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:
        # Tell DRF which model this serializer works with
        model = UserProfile
        # '__all__' includes every field defined on the model
        fields = '__all__'
        # These fields are set automatically by Django — never let the API change them
        # 'id' is auto-generated as a UUID, 'created_at'/'updated_at' are auto-timestamps
        read_only_fields = ['id', 'created_at', 'updated_at']

    # Methods named validate_<fieldname> are called automatically during .is_valid()
    # If you raise ValidationError, DRF adds the message to .errors[fieldname]
    # and the overall is_valid() returns False
    def validate_username(self, value: str) -> str:
        # strip() removes leading and trailing whitespace from the input
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError(
                "Username must be at least 3 characters long."
            )
        # re.fullmatch checks if the ENTIRE value matches the pattern (not just the start)
        # [a-zA-Z0-9_]+ means: only letters (upper/lowercase), digits, and underscores
        # no spaces, hyphens, or special characters allowed
        if not re.fullmatch(r'[a-zA-Z0-9_]+', value):
            raise serializers.ValidationError(
                "Username may only contain letters, numbers, and underscores."
            )
        return value

    def validate_full_name(self, value: str) -> str:
        # After stripping whitespace, the name must not be empty
        # This catches inputs like "   " (only spaces)
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Full name cannot be blank.")
        return value

    def validate_weight(self, value):
        # value is None when the field was not provided (it's optional)
        # We only validate if a value was actually given
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                "Weight must be a positive number (in kg)."
            )
        return value

    def validate_height(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                "Height must be a positive number (in cm)."
            )
        return value
