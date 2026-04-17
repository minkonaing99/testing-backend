# users/tests.py
from django.test import TestCase
from rest_framework import serializers as drf_serializers

# We import the serializer we're ABOUT TO write.
# These tests will fail until serializers.py exists.
from .serializers import UserProfileSerializer


# Minimum valid data — all required fields with acceptable values.
# We reuse this as a base and override specific fields in each test.
VALID_DATA = {
    'username': 'john_doe',
    'full_name': 'John Doe',
    'email': 'john@example.com',
}


class SerializerValidationTests(TestCase):
    """Test that the serializer accepts valid data and rejects invalid data."""

    def test_valid_data_passes(self):
        # A complete, valid payload should pass without errors
        serializer = UserProfileSerializer(data=VALID_DATA)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_username_too_short_rejected(self):
        # Usernames shorter than 3 characters must be rejected
        data = {**VALID_DATA, 'username': 'ab'}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_username_with_spaces_rejected(self):
        # Spaces in usernames must be rejected (only letters, numbers, underscores allowed)
        data = {**VALID_DATA, 'username': 'john doe'}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_username_with_special_chars_rejected(self):
        # Special characters like ! @ # must be rejected
        data = {**VALID_DATA, 'username': 'john!'}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_full_name_blank_rejected(self):
        # A full_name that is only whitespace should be rejected after stripping
        data = {**VALID_DATA, 'full_name': '   '}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('full_name', serializer.errors)

    def test_negative_weight_rejected(self):
        # Weight must be positive — negative weight is physically impossible
        data = {**VALID_DATA, 'weight': '-5.00'}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('weight', serializer.errors)

    def test_zero_weight_rejected(self):
        # Zero weight is also invalid
        data = {**VALID_DATA, 'weight': '0'}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('weight', serializer.errors)

    def test_negative_height_rejected(self):
        # Height must be positive — same reasoning as weight
        data = {**VALID_DATA, 'height': '-170.00'}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('height', serializer.errors)

    def test_optional_fields_can_be_omitted(self):
        # birthday, address, postal_code, weight, height, phone_number are all optional
        serializer = UserProfileSerializer(data=VALID_DATA)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_invalid_email_rejected(self):
        # DRF's EmailField must reject values that aren't valid email addresses
        data = {**VALID_DATA, 'email': 'not-an-email'}
        serializer = UserProfileSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
