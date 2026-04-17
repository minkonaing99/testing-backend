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


# --- ADD TO BOTTOM OF users/tests.py ---
from rest_framework.test import APIClient
from rest_framework import status
from .models import UserProfile


# A helper constant so we don't repeat the URL string in every test
LIST_URL = '/api/users/'


class UserListCreateViewTests(TestCase):
    """Test GET /api/users/ (list all) and POST /api/users/ (create one)."""

    def setUp(self):
        # setUp runs before EVERY test method.
        # APIClient is DRF's test client — it's like requests.get() but for tests.
        # It automatically handles JSON serialization and sets correct headers.
        self.client = APIClient()

    def test_list_returns_200_when_empty(self):
        # GET /api/users/ with no users in the database should return an empty list
        response = self.client.get(LIST_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_list_returns_all_users(self):
        # Create two users directly in the database (bypassing the API)
        # then verify the list endpoint returns both
        UserProfile.objects.create(
            username='user1', full_name='User One', email='user1@example.com'
        )
        UserProfile.objects.create(
            username='user2', full_name='User Two', email='user2@example.com'
        )
        response = self.client.get(LIST_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_create_user_returns_201(self):
        # POST with valid data should create the user and return 201 Created
        payload = {
            'username': 'john_doe',
            'full_name': 'John Doe',
            'email': 'john@example.com',
        }
        response = self.client.post(LIST_URL, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_user_returns_created_data(self):
        # The response body should contain the newly created user's data
        payload = {
            'username': 'john_doe',
            'full_name': 'John Doe',
            'email': 'john@example.com',
        }
        response = self.client.post(LIST_URL, payload, format='json')
        self.assertEqual(response.data['username'], 'john_doe')
        self.assertEqual(response.data['email'], 'john@example.com')
        # The response should include auto-generated fields
        self.assertIn('id', response.data)
        self.assertIn('created_at', response.data)

    def test_create_user_saves_to_database(self):
        # After a successful POST, the record should exist in the database
        payload = {
            'username': 'john_doe',
            'full_name': 'John Doe',
            'email': 'john@example.com',
        }
        self.client.post(LIST_URL, payload, format='json')
        self.assertTrue(UserProfile.objects.filter(email='john@example.com').exists())

    def test_create_duplicate_email_returns_400(self):
        # The database has a UNIQUE constraint on email — second request must fail
        UserProfile.objects.create(
            username='existing', full_name='Existing User', email='john@example.com'
        )
        payload = {'username': 'john_doe', 'full_name': 'John Doe', 'email': 'john@example.com'}
        response = self.client.post(LIST_URL, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_duplicate_username_returns_400(self):
        UserProfile.objects.create(
            username='john_doe', full_name='Existing User', email='other@example.com'
        )
        payload = {'username': 'john_doe', 'full_name': 'John Doe', 'email': 'john@example.com'}
        response = self.client.post(LIST_URL, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_missing_required_fields_returns_400(self):
        # Sending an empty body must return 400 with field error details
        response = self.client.post(LIST_URL, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # DRF returns each missing required field as a key in the error response
        self.assertIn('username', response.data)
        self.assertIn('full_name', response.data)
        self.assertIn('email', response.data)
