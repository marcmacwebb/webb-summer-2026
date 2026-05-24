# Webb Summer 2026

A warm, family-friendly summer planner for Marc & Becky — iPad-first, PIN-gated, seeded with every Utah County festival, carnival, and rodeo we could find.

## Run locally
```bash
pip install -r requirements.txt
FAMILY_PIN=webb2026 python wsgi.py
# → open http://localhost:5051
```

Default PIN locally is `webb2026`. Set `FAMILY_PIN` env var to change.

## Deploy to Render
1. Push this repo to GitHub.
2. In Render → New → Blueprint → point at the repo.
3. Render reads `render.yaml`, spins up the web service + free Postgres.
4. Set the `FAMILY_PIN` env var to whatever you & Becky pick.

URL will be: `webb-summer-2026.onrender.com`

## What's inside
- **Month view** — color-coded by category, suggestions shown dashed
- **Agenda view** — grouped by month, filter by category chips
- **Add / edit / delete** — full PIN-gated CRUD
- **Suggestions** — 27 Utah County events pre-loaded; one tap to adopt
- **Light + dark** — auto from system preference
- **iPad/mobile-first** — bottom tab bar, 44px+ touch targets

## Categories
festival · rodeo · fireworks · family · birthday · travel · church · work · date · kids · other
