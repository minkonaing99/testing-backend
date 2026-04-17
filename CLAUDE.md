# testing-backend

Summary: A beginner-oriented Django REST API that exposes full CRUD for a `UserProfile` model backed by Supabase (PostgreSQL). Designed to be tested via Postman with no frontend.

## Commands
- test: `python manage.py test`
- dev: `python manage.py runserver`
- migrate: `python manage.py migrate`
- makemigrations: `python manage.py makemigrations`

## Architecture
- `config/`: Django project settings, root URL conf, and WSGI entry point
- `users/`: The only app — model, serializer, views, URLs, migrations, and tests
- `docs/`: SETUP.md, API.md, POSTMAN.md, and superpowers specs/plans
- `manage.py` is the entry point; requests flow config/urls.py → users/urls.py → views.py → serializers.py → models.py → Supabase PostgreSQL

## Code Style
- Language: Python 3.14
- Formatter: None configured (auto-formatting via Claude Code hooks)
- Linter: None configured
- UUID primary keys on all models
- Explicit APIView subclasses (no ViewSets) — each HTTP method written out for readability
- `get_object_or_404` for all single-object lookups; `is_valid(raise_exception=True)` for all writes
- Tests run against in-memory SQLite — no live Supabase connection required

## Rules
- Never commit .env files.
- Never modify migrations directly — always use `makemigrations`.
- Never install packages without asking.
- Never push to main without tests passing.
- Never use `null=True` on CharField/TextField — use `blank=True, default=''` instead.
- Never widen `max_digits` on DecimalField without a new migration.
- Never expose `SECRET_KEY` or `DATABASE_URL` in source code.
- Never skip the `re.fullmatch` pattern — `re.match` with anchors is fragile.

## Lessons Learned
- `DATABASES['default']['TEST']['ENGINE']` is ignored by Django's test runner — override the entire `DATABASES['default']` dict using `if 'test' in sys.argv:` for reliable SQLite isolation.
- `dj-database-url` crossed a major version boundary (2.x → 3.x); always pin `>=3.0,<4.0` to avoid silent breakage.
- `DEBUG=True` in `.env.example` is dangerous for beginners who copy it verbatim — default to `DEBUG=False`.
- `re.match(r'^pattern$', value)` is fragile if anchors are accidentally removed; use `re.fullmatch(r'pattern', value)` instead.
- `DecimalField(max_digits=5)` caps at 999.99 — physical measurements (weight/height) need `max_digits=6` for values like 1200.00.
