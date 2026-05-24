# Webb Summer 2026 — agent notes

Family summer planner. Flask + SQLAlchemy + gunicorn, matches the Webb Family Finances pattern.

## Stack
- Flask 3, Flask-SQLAlchemy, no Flask-Login (simple session PIN)
- SQLite local (instance/summer.db), Postgres on Render via DATABASE_URL
- Vanilla HTML + CSS, no JS framework

## Auth
Session-cookie PIN gate. Env var `FAMILY_PIN` (default `webb2026`).
`@login_required` decorator on every calendar/event route.

## Data model
Single `Event` table. `is_suggestion=True` rows are the seeded Utah County festivals; user can "adopt" them, which flips `is_suggestion=False, is_planned=True`.

## Seed
`app/seed_data.py` is idempotent — runs on every boot, only inserts new suggestions.
To add to the list, edit `SUGGESTIONS` and redeploy.

## Routes
- `/` month view
- `/agenda` list view, ?cat= filter, ?suggestions=0|1
- `/events/new`, `/events/<id>/edit`, `/events/<id>/delete`
- `/events/<id>/adopt`, `/events/<id>/unadopt`
- `/auth/login`, `/auth/logout`

## Conventions
- Warm/playful palette: coral + sage + sun + sky + lavender (no YDS — this is personal)
- Caveat handwritten font for hero/month headers, system rounded elsewhere
- iPad-first; bottom nav on mobile, sticky top nav on tablet+

## Don't
- Don't add Flask-Login here; PIN gate is intentional for family ease
- Don't pull in YDS tokens — this is the family/personal palette
- Don't break the seed idempotency (Becky will rage if her edits get wiped)
