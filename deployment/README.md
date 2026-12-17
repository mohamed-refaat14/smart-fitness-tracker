# Deployment

The application is a single Flask service with an SQLite database. The repository ships a container image and a compose file; both live at the repository root.

## Configuration

| Variable | Required | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | yes in production | Signs the session cookie and the CSRF tokens. The application falls back to a development value when it is unset, which must not be used outside a demo. |
| `FLASK_DEBUG` | no | Keep it unset or `0` in production. |

A template with the expected keys is in `.env.example` at the repository root. Copy it to `.env` and replace the value before starting the service.

## Run with Docker Compose

```
SECRET_KEY="<a long random string>" docker compose up --build -d
```

The service listens on port 5000 and mounts `./instance` into the container, so `instance/fitness.db` persists across restarts and rebuilds. Remove the volume mount to run the container with an empty database every time.

## Run without Docker

```
uv sync --frozen --no-dev
SECRET_KEY="<a long random string>" uv run flask --app run:app run --host=0.0.0.0 --port=5000
```

Binding `0.0.0.0` is what makes the service reachable from outside the machine; `run.py` binds to `127.0.0.1` and is meant for local development only.

## Notes before hosting

- Put the service behind a reverse proxy that terminates TLS; the development server is not intended for public traffic.
- Keep `instance/` on a persistent volume. The SQLite file is the whole state of the application.
- The database schema is created on first start. There are no migrations, so a schema change requires recreating the database or migrating it by hand.
- Back up `instance/fitness.db` before upgrading.
