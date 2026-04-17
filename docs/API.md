# API Reference

**Base URL:** `http://localhost:8000`

All requests and responses use JSON. Set the `Content-Type: application/json` header on all POST, PUT, and PATCH requests.

---

## POST /api/users/

Create a new user profile.

**Required fields:** `username`, `full_name`, `email`

**Request Body:**
```json
{
  "username": "john_doe",
  "full_name": "John Doe",
  "email": "john@example.com",
  "birthday": "1990-01-15",
  "address": "123 Main Street, New York",
  "postal_code": "10001",
  "phone_number": "+12125551234",
  "weight": 70.50,
  "height": 175.00,
  "is_disabled": false
}
```

**Success Response — 201 Created:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "full_name": "John Doe",
  "email": "john@example.com",
  "birthday": "1990-01-15",
  "address": "123 Main Street, New York",
  "postal_code": "10001",
  "phone_number": "+12125551234",
  "weight": "70.50",
  "height": "175.00",
  "is_disabled": false,
  "created_at": "2026-04-17T12:00:00.000000Z",
  "updated_at": "2026-04-17T12:00:00.000000Z"
}
```

**Error Response — 400 Bad Request (validation failed):**
```json
{
  "username": ["Username must be at least 3 characters long."],
  "email": ["Enter a valid email address."]
}
```

**Error Response — 400 Bad Request (duplicate email):**
```json
{
  "email": ["user profile with this email already exists."]
}
```

---

## GET /api/users/

List all user profiles.

**Request Body:** None

**Success Response — 200 OK:**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "john_doe",
    "full_name": "John Doe",
    "email": "john@example.com",
    "birthday": "1990-01-15",
    "address": "123 Main Street, New York",
    "postal_code": "10001",
    "phone_number": "+12125551234",
    "weight": "70.50",
    "height": "175.00",
    "is_disabled": false,
    "created_at": "2026-04-17T12:00:00.000000Z",
    "updated_at": "2026-04-17T12:00:00.000000Z"
  }
]
```

Returns an empty array `[]` when no users exist.

---

## GET /api/users/{id}/

Get a single user profile by UUID.

**URL parameter:** `id` — the UUID of the user (e.g., `550e8400-e29b-41d4-a716-446655440000`)

**Request Body:** None

**Success Response — 200 OK:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "full_name": "John Doe",
  "email": "john@example.com",
  "birthday": "1990-01-15",
  "address": "123 Main Street, New York",
  "postal_code": "10001",
  "phone_number": "+12125551234",
  "weight": "70.50",
  "height": "175.00",
  "is_disabled": false,
  "created_at": "2026-04-17T12:00:00.000000Z",
  "updated_at": "2026-04-17T12:00:00.000000Z"
}
```

**Error Response — 404 Not Found:**
```json
{
  "detail": "No UserProfile matches the given query."
}
```

---

## PUT /api/users/{id}/

Full update — replace all fields on an existing user. All required fields must be included.

**URL parameter:** `id` — the UUID of the user

**Request Body:** Same structure as POST (all required fields must be present)
```json
{
  "username": "john_updated",
  "full_name": "John Updated",
  "email": "john_updated@example.com",
  "birthday": "1990-01-15",
  "address": "456 New Street",
  "postal_code": "10002",
  "phone_number": "+19175551234",
  "weight": 72.00,
  "height": 175.00,
  "is_disabled": false
}
```

**Success Response — 200 OK:** Same structure as GET single user, with updated values.

**Error Response — 400 Bad Request:** Same structure as POST errors.

**Error Response — 404 Not Found:** Same as GET single user 404.

---

## PATCH /api/users/{id}/

Partial update — update only the fields you include. Other fields are unchanged.

**URL parameter:** `id` — the UUID of the user

**Request Body:** Only the fields you want to change
```json
{
  "full_name": "John Smith",
  "weight": 75.00
}
```

**Success Response — 200 OK:** The full user object with updated values.

**Error Response — 400 Bad Request:** Validation errors for the provided fields only.

**Error Response — 404 Not Found:** Same as GET single user 404.

---

## DELETE /api/users/{id}/

Delete a user profile.

**URL parameter:** `id` — the UUID of the user

**Request Body:** None

**Success Response — 204 No Content:** Empty body. The user has been deleted.

**Error Response — 404 Not Found:** Same as GET single user 404.

---

## Validation Rules

| Field | Rule |
|-------|------|
| `username` | Min 3 characters. Letters, numbers, underscores only. |
| `full_name` | Required. Cannot be blank or only whitespace. |
| `email` | Must be a valid email format. Must be unique. |
| `weight` | Must be a positive number if provided (in kg). |
| `height` | Must be a positive number if provided (in cm). |

---

## HTTP Status Code Reference

| Code | Meaning | When you see it |
|------|---------|----------------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Validation failed or duplicate field |
| 404 | Not Found | UUID doesn't exist in the database |
