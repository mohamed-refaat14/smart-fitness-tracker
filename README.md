# Smart Health and Fitness Tracker

CSAI 203 Introduction to Software Engineering - Fall 2026, Zewail City of Science, Technology and Innovation.

**Team:** Mohamed Refaat (202400359, representative) - Ziad Abdullah (202401525) - Mohamed Ahmed Fayad (202402220) - Belal Fekry (202401330)

## What the application does

A single-user web application for recording exercise, meals, water intake and body weight, and for following progress against personal goals. Each account keeps its own records; routines and saved foods are private to their owner.

- Accounts, login and profile (FR01-FR03)
- Goals and target weight (FR04-FR05)
- Exercise log, corrections and a weekly exercise chart (FR06-FR07, FR14)
- Meals, saved foods, daily totals and nutrition charts (FR08-FR13)
- Body weight and weight progress (FR15-FR16)
- Routines (FR17-FR18)
- Water intake (FR19-FR20)
- Dashboard with today's totals and a dark interface that works at 390 px and 1366 px (NFR04)

The full requirement list is in `docs/CSAI203_SRS_202400359.pdf`.

## Technology

Flask with an application factory and Blueprints, SQLAlchemy over SQLite, Flask-Login, Flask-WTF with CSRF protection, Jinja2 templates extending a shared `base.html`, Chart.js for the charts. Dependencies are declared in `pyproject.toml` and locked in `uv.lock`; Python 3.12 is required (`.python-version`).

## Requirements

Either:
- Python 3.12 and [uv](https://docs.astral.sh/uv/), or
- Docker with Docker Compose.

## Run it locally

```
uv sync
uv run python seed_demo.py        # optional: 20 demo records and the demo account
uv run flask --app run:app run --debug
```

Then open http://127.0.0.1:5000. The demo account created by `seed_demo.py` is `demo@example.com` with the password `demo1234`.

The SQLite database is created on first start at `instance/fitness.db`.

## Run it with Docker

```
docker compose up --build
```

The compose file builds the image from the `Dockerfile`, publishes port 5000 and mounts `./instance` so the database survives a rebuild. Set `SECRET_KEY` in the environment to override the development default.

## Tests

```
uv run pytest -q
```

The suite holds 28 tests across `tests/test_exercise.py` and `tests/test_nutrition.py`. Each test builds the application against a temporary database, so running it never touches your data.

## Project layout

```
src/            application package (models, controllers, services, templates, static)
tests/          pytest suite
docs/           SRS and design document
deployment/     deployment notes and configuration
Dockerfile      container image
docker-compose.yml
pyproject.toml  dependencies and pytest configuration
run.py          development entry point
```

## Documentation

- `docs/` - Software Requirements Specification (Phase 2) and Software Design Document (Phase 3)
- `deployment/README.md` - deployment instructions and configuration
