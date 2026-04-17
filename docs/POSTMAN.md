# Testing with Postman

This guide walks you through testing every API endpoint using Postman. Make sure the Django server is running (`python manage.py runserver`) before you start.

---

## Step 1: Install Postman

Download and install Postman from https://www.postman.com/downloads/. The free plan is all you need.

---

## Step 2: Create a Collection

A collection is a folder of related API requests. We'll keep all our requests here.

1. Open Postman
2. In the left sidebar, click **Collections** → **+** (New Collection)
3. Name it: `UserProfile API`
4. Click **Create**

---

## Step 3: Set a Base URL Variable

Instead of typing `http://localhost:8000` in every request, we'll save it as a variable.

1. Click the **Environments** icon (eye icon) in the top right
2. Click **Add** → name it `Local`
3. Add a variable:
   - Variable: `BASE_URL`
   - Initial value: `http://localhost:8000`
   - Current value: `http://localhost:8000`
4. Click **Save**
5. Select `Local` from the environment dropdown in the top right

Now you can use `{{BASE_URL}}` in your request URLs.

---

## Test 1: Create a User (POST)

1. In your `UserProfile API` collection, click **Add a request**
2. Name it: `Create User`
3. Set method to **POST**
4. Set URL to: `{{BASE_URL}}/api/users/`
5. Click the **Body** tab → select **raw** → select **JSON** from the dropdown
6. Paste this JSON:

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

7. Click **Send**

**Expected result:**
- Status: `201 Created`
- Response body contains the created user with an `id` field (UUID)
- **Copy the `id` value** — you'll need it for the requests below

**Test validation (try sending invalid data):**

Paste this and click Send:
```json
{
  "username": "ab",
  "full_name": "John Doe",
  "email": "john@example.com"
}
```

Expected: `400 Bad Request` with `"username": ["Username must be at least 3 characters long."]`

---

## Test 2: List All Users (GET)

1. Add a request named: `List Users`
2. Set method to **GET**
3. Set URL to: `{{BASE_URL}}/api/users/`
4. No body needed
5. Click **Send**

**Expected result:**
- Status: `200 OK`
- Response body is an array containing the user you created in Test 1

---

## Test 3: Get a Single User (GET)

1. Add a request named: `Get User`
2. Set method to **GET**
3. Set URL to: `{{BASE_URL}}/api/users/PASTE-YOUR-UUID-HERE/`
   (Replace `PASTE-YOUR-UUID-HERE` with the `id` from Test 1)
4. No body needed
5. Click **Send**

**Expected result:**
- Status: `200 OK`
- Response body is the single user object

**Test 404:**
Change the UUID in the URL to `00000000-0000-0000-0000-000000000000` and click Send.
Expected: `404 Not Found`

---

## Test 4: Full Update (PUT)

1. Add a request named: `Full Update User`
2. Set method to **PUT**
3. Set URL to: `{{BASE_URL}}/api/users/PASTE-YOUR-UUID-HERE/`
4. Body → raw → JSON:

```json
{
  "username": "john_updated",
  "full_name": "John Updated",
  "email": "john_updated@example.com",
  "birthday": "1990-01-15",
  "address": "456 New Avenue",
  "postal_code": "10002",
  "phone_number": "+19175551234",
  "weight": 72.00,
  "height": 175.00,
  "is_disabled": false
}
```

5. Click **Send**

**Expected result:**
- Status: `200 OK`
- Response body shows the updated values

---

## Test 5: Partial Update (PATCH)

1. Add a request named: `Partial Update User`
2. Set method to **PATCH**
3. Set URL to: `{{BASE_URL}}/api/users/PASTE-YOUR-UUID-HERE/`
4. Body → raw → JSON (only the fields you want to change):

```json
{
  "full_name": "John Smith",
  "weight": 75.00
}
```

5. Click **Send**

**Expected result:**
- Status: `200 OK`
- `full_name` is now `"John Smith"` and `weight` is `"75.00"`
- `username`, `email`, and other fields are **unchanged**

---

## Test 6: Delete a User (DELETE)

1. Add a request named: `Delete User`
2. Set method to **DELETE**
3. Set URL to: `{{BASE_URL}}/api/users/PASTE-YOUR-UUID-HERE/`
4. No body needed
5. Click **Send**

**Expected result:**
- Status: `204 No Content`
- Response body is empty

**Verify deletion:**
Run the **Get User** request (Test 3) with the same UUID.
Expected: `404 Not Found` — the user no longer exists.

---

## Quick Reference: All Requests

| Test | Method | URL |
|------|--------|-----|
| Create User | POST | `{{BASE_URL}}/api/users/` |
| List Users | GET | `{{BASE_URL}}/api/users/` |
| Get User | GET | `{{BASE_URL}}/api/users/{id}/` |
| Full Update | PUT | `{{BASE_URL}}/api/users/{id}/` |
| Partial Update | PATCH | `{{BASE_URL}}/api/users/{id}/` |
| Delete User | DELETE | `{{BASE_URL}}/api/users/{id}/` |

Replace `{id}` with the actual UUID of the user you want to operate on.
