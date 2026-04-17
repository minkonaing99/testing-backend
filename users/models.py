# users/models.py
import uuid
from django.db import models


# A Django model is a Python class that maps to a database table.
# When you run `python manage.py makemigrations`, Django reads these fields
# and generates SQL to create the table in your database.
class UserProfile(models.Model):

    # UUID primary key.
    # We use UUIDs instead of integers because:
    # - UUIDs are globally unique — no collisions if you ever merge databases
    # - They don't reveal how many users you have (integers do: user #1 vs user #100000)
    # - They're safer to expose in URLs than sequential integers
    # default=uuid.uuid4 means: auto-generate a new UUID when a record is created
    # editable=False means: once set, the ID can never be changed through the API
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    # unique=True adds a UNIQUE constraint in the database table.
    # Django rejects any attempt to create two users with the same username.
    # max_length=150 is the maximum number of characters allowed.
    username = models.CharField(max_length=150, unique=True)

    # blank=False (the default) means the serializer requires this field.
    # Django will return a validation error if it's missing or empty.
    full_name = models.CharField(max_length=200)

    # null=True allows the database column to store NULL (absence of a value).
    # blank=True allows the serializer/form to accept an empty or missing value.
    # Both are needed for truly optional fields.
    # Using only null=True would reject empty strings at the form/serializer level.
    # Using only blank=True would fail when trying to save NULL to a non-nullable column.
    birthday = models.DateField(null=True, blank=True)

    # TextField stores unlimited-length text (no max_length required).
    # CharField requires a max_length. Use TextField for addresses, descriptions, etc.
    # default='' means the column stores an empty string when no value is provided
    address = models.TextField(blank=True, default='')

    postal_code = models.CharField(max_length=20, blank=True, default='')

    # BooleanField stores True or False in the database.
    # default=False means all new users are active (not disabled) unless you say otherwise.
    is_disabled = models.BooleanField(default=False)

    # Weight in kilograms (e.g., 72.50). max_digits=6 supports values up to 9999.99 kg.
    # We use DecimalField instead of FloatField because FloatField has rounding errors
    # due to how computers store floating-point numbers — DecimalField is always exact.
    weight = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    # Height in centimetres (e.g., 175.50). max_digits=6 supports values up to 9999.99 cm.
    height = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    # EmailField is a CharField that validates the value looks like "something@domain.tld"
    # unique=True means no two users can share the same email address
    email = models.EmailField(unique=True)

    # Optional phone number. blank=True allows omitting it.
    # We use blank=True with default='' (empty string) instead of null=True
    # to be consistent with other optional text fields (address, postal_code).
    # This avoids having two ways to represent "empty" (NULL vs "") in the database.
    phone_number = models.CharField(max_length=20, blank=True, default='')

    # auto_now_add=True sets this field to the current UTC time ONCE when the record
    # is first saved to the database. The value never changes after that.
    created_at = models.DateTimeField(auto_now_add=True)

    # auto_now=True updates this field to the current UTC time on EVERY save.
    # This means it's always the time of the most recent change.
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Default ordering: newest records first when you call UserProfile.objects.all()
        ordering = ['-created_at']
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        # This is what shows up in the Django shell and error messages
        return f"{self.username} ({self.email})"
