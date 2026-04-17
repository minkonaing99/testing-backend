# Setup Guide

This guide walks you through setting up the project from zero to a running local server connected to Supabase.

---

## Prerequisites

Before starting, make sure you have:

- **Python 3.11 or higher** — check with `python3 --version`
- **pip** — check with `pip3 --version`
- **Postman** — download at https://www.postman.com/downloads/
- A **Supabase account** (free) — sign up at https://supabase.com

---

## Step 1: Create a Supabase Project

Supabase gives you a free PostgreSQL database in the cloud. Django will connect to it as if it were a regular PostgreSQL server.

1. Go to https://supabase.com and click **Sign Up** (use GitHub login if you have it)
2. Click **New project**
3. Fill in:
   - **Organization**: your username (auto-created)
   - **Project name**: `testing-backend` (or anything you like)
   - **Database password**: click **Generate a password** — save this somewhere safe, you'll need it in a moment
   - **Region**: choose the one closest to you
4. Click **Create new project**
5. Wait 1-2 minutes for the project to be provisioned (you'll see a loading screen)

---

## Step 2: Get Your Database URL

1. In your Supabase project dashboard, click **Project Settings** (gear icon, bottom left)
2. Click **Database** in the left sidebar
3. Scroll down to **Connection string**
4. Click the **URI** tab
5. Copy the connection string — it looks like:
   ```
   postgresql://postgres:[YOUR-PASSWORD]@db.abcdefghijkl.supabase.co:5432/postgres
   ```
6. Replace `[YOUR-PASSWORD]` with the database password you generated in Step 1

> **Keep this URL secret.** It grants full access to your database. Never commit it to git.

---

## Step 3: Set Up Your Python Environment

Open a terminal and navigate to the project folder:

```bash
cd path/to/testing-backend
```

Create a virtual environment (an isolated Python installation for this project only):

```bash
python3 -m venv venv
```

Activate it:

```bash
# macOS / Linux
source venv/bin/activate

# Windows (Command Prompt)
venv\Scripts\activate.bat

# Windows (PowerShell)
venv\Scripts\Activate.ps1
```

Your terminal prompt will now show `(venv)` — this means the virtual environment is active.

> **Why a virtual environment?** Without one, Python packages install globally and different projects can conflict. A venv gives each project its own isolated set of packages.

---

## Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **Django** — the web framework
- **djangorestframework** — adds API tools (serializers, views, response helpers)
- **dj-database-url** — converts a DATABASE_URL string into Django's database config format
- **psycopg2-binary** — the driver Django uses to talk to PostgreSQL
- **python-dotenv** — reads `.env` files and loads them into environment variables

---

## Step 5: Create Your .env File

Copy the example file:

```bash
cp .env.example .env
```

Open `.env` in your text editor and fill in your values:

```
SECRET_KEY=some-long-random-string-here
DEBUG=True
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT-REF].supabase.co:5432/postgres
ALLOWED_HOSTS=localhost,127.0.0.1
```

**Generate a SECRET_KEY** — visit https://djecrety.ir/ and copy the generated key into your `.env`.

> **Why a .env file?** Environment variables keep secrets out of your code. If your code is on GitHub, `.env` is in `.gitignore` so it never gets committed. The `.env.example` file shows collaborators which variables they need without exposing real values.

---

## Step 6: Run Migrations

Migrations tell your database to create the `users_userprofile` table based on the model in `users/models.py`.

```bash
python manage.py migrate
```

You should see output like:
```
Operations to perform:
  Apply all migrations: contenttypes, users
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying users.0001_initial... OK
```

If you go back to Supabase → **Table Editor**, you'll see the `users_userprofile` table has been created.

---

## Step 7: Start the Development Server

```bash
python manage.py runserver
```

You should see:
```
Django version 5.x, using settings 'config.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

Your API is now running at `http://localhost:8000`.

---

## Step 8: Verify It Works

Open a new terminal tab (keep the server running) and run:

```bash
curl http://localhost:8000/api/users/
```

You should get:
```json
[]
```

An empty array means the API is working and the database is connected. Now open `docs/POSTMAN.md` to start testing.

---

## Running Tests

Tests run against an in-memory SQLite database — no Supabase connection needed:

```bash
python manage.py test users -v 2
```

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'django'`**
→ Your virtual environment isn't activated. Run `source venv/bin/activate`.

**`django.db.utils.OperationalError: could not connect to server`**
→ Check your `DATABASE_URL` in `.env`. Make sure you replaced `[YOUR-PASSWORD]` with your actual password.

**`django.core.exceptions.ImproperlyConfigured: DATABASE_URL not set`**
→ Make sure `.env` exists in the project root and `DATABASE_URL` is set.
