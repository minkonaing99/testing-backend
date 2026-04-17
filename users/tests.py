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


# --- ADD TO BOTTOM OF users/tests.py ---
import uuid as uuid_module  # rename to avoid shadowing the `uuid` field name


class UserDetailViewTests(TestCase):
    """Test GET, PUT, PATCH, DELETE on /api/users/<uuid>/"""

    def setUp(self):
        self.client = APIClient()
        # Create a real user in the test database before each test runs.
        # We use this object's .id to build URLs for the detail endpoint.
        self.user = UserProfile.objects.create(
            username='john_doe',
            full_name='John Doe',
            email='john@example.com',
        )
        # Convenience: the URL for this specific user
        self.detail_url = f'/api/users/{self.user.id}/'

    # --- GET tests ---

    def test_get_user_returns_200(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_user_returns_correct_data(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.data['username'], 'john_doe')
        self.assertEqual(response.data['email'], 'john@example.com')
        # The id in the response should match what we created
        self.assertEqual(response.data['id'], str(self.user.id))

    def test_get_nonexistent_user_returns_404(self):
        # Generate a random UUID that doesn't exist in the database
        fake_id = uuid_module.uuid4()
        response = self.client.get(f'/api/users/{fake_id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # --- PUT tests ---

    def test_full_update_returns_200(self):
        # PUT requires ALL required fields — it's a full replacement
        payload = {
            'username': 'john_updated',
            'full_name': 'John Updated',
            'email': 'updated@example.com',
        }
        response = self.client.put(self.detail_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_full_update_changes_fields(self):
        payload = {
            'username': 'john_updated',
            'full_name': 'John Updated',
            'email': 'updated@example.com',
        }
        response = self.client.put(self.detail_url, payload, format='json')
        self.assertEqual(response.data['username'], 'john_updated')
        self.assertEqual(response.data['full_name'], 'John Updated')

    def test_full_update_nonexistent_user_returns_404(self):
        payload = {'username': 'x', 'full_name': 'X', 'email': 'x@x.com'}
        response = self.client.put(f'/api/users/{uuid_module.uuid4()}/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # --- PATCH tests ---

    def test_partial_update_returns_200(self):
        # PATCH only requires the fields you want to change
        payload = {'full_name': 'Partially Updated'}
        response = self.client.patch(self.detail_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_partial_update_only_changes_provided_fields(self):
        payload = {'full_name': 'New Name'}
        response = self.client.patch(self.detail_url, payload, format='json')
        # full_name should be changed
        self.assertEqual(response.data['full_name'], 'New Name')
        # username should NOT be changed — we didn't include it in the PATCH
        self.assertEqual(response.data['username'], 'john_doe')

    def test_partial_update_nonexistent_user_returns_404(self):
        payload = {'full_name': 'New Name'}
        response = self.client.patch(f'/api/users/{uuid_module.uuid4()}/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # --- DELETE tests ---

    def test_delete_user_returns_204(self):
        # 204 No Content is the correct status for a successful DELETE
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_user_removes_from_database(self):
        self.client.delete(self.detail_url)
        # After deletion, the user should no longer exist in the database
        self.assertFalse(UserProfile.objects.filter(id=self.user.id).exists())

    def test_delete_nonexistent_user_returns_404(self):
        response = self.client.delete(f'/api/users/{uuid_module.uuid4()}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
