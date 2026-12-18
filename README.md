# Smart Health and Fitness Tracker

**CSAI 203 · Introduction to Software Engineering · Fall 2026**
University of Science and Technology, Zewail City

We built this Flask app to track meals, exercise, water and weight in one place. Each user has a private account. The dashboard compares today's intake with personal goals, and the charts show how activity, nutrition and weight change over time.

## Team

| Name | Student ID | Main contribution |
| --- | --- | --- |
| Mohamed Refaat (team representative) | 202400359 | Meals, saved foods and nutrition charts |
| Belal Fekry | 202401330 | Accounts, profiles and water tracking |
| Mohamed Ahmed Fayad | 202402220 | Exercise logs, weekly activity and routines |
| Ziad Abdullah | 202401525 | Goals, dashboard and weight tracking |

## Run locally

Install [uv](https://docs.astral.sh/uv/) and Git. We use Python 3.12. If you downloaded the project ZIP, extract it and open a terminal in the folder containing `pyproject.toml`. Otherwise, clone the repository:

```powershell
git clone https://github.com/mohamed-refaat14/smart-fitness-tracker.git
cd smart-fitness-tracker
```

Install the locked dependencies. This creates a local virtual environment in `.venv`.

```powershell
uv sync --locked
```

For the first run, copy [.env.example](.env.example) to `.env` and replace the placeholder with a random key. The following PowerShell commands do this without overwriting an existing `.env`:

```powershell
if (!(Test-Path .env)) {
    $key = uv run python -c "import secrets; print(secrets.token_hex(32))"
    (Get-Content .env.example) -replace '^SECRET_KEY=.*', "SECRET_KEY=$key" | Set-Content .env -Encoding ascii
}
```

Start the app from the project folder:

```powershell
uv run flask --app run:app run
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Register an account, set your goals, then add a meal under **Nutrition** or log an activity under **Exercises**. Open the dashboard to check your totals. Press Ctrl+C in the terminal to stop the server.

The Flask command loads `.env` before the app starts. Keep your key private and reuse it across restarts. Only commit the example file.

## Run with Docker instead

Install Docker with Compose. In the project folder, copy `.env.example` to `.env` if needed and replace the placeholder with a long, random secret. You do not need a local Python installation for this option.

```powershell
docker compose up --build
```

Open the same address as above. To stop the container, run `docker compose down` in a second terminal. Compose maps port 5000 and shares the local `instance/` folder. Stop the local Flask server before starting Docker.

## Try the demo data

On a fresh demo database, run **one** of the following commands:

| Setup | Command |
| --- | --- |
| Local | `uv run python seed_demo.py` |
| Running Compose service | `docker compose exec web python seed_demo.py` |

Sign in with `demo@example.com` and `demo1234`. The script creates 8 meals, 6 exercises and 6 weight entries. Running it again replaces the demo account and its meal, exercise and weight history. Use a separate account for your own records.

## Database and tests

Flask-SQLAlchemy creates the SQLite database at `instance/fitness.db` on first run. The [models](src/models/) define the tables. If an older database reports a missing column, back it up before migrating it. Starting the app creates missing tables but does not update existing columns.

After local setup, run the automated tests from the project root:

```powershell
uv run pytest -q
```

## Project files

| Location | Contents |
| --- | --- |
| [src/models](src/models/) | Database tables and relationships |
| [src/controllers](src/controllers/) | Flask routes grouped by feature |
| [src/templates](src/templates/) and [src/static](src/static/) | Jinja pages, styles and JavaScript |
| [src/forms](src/forms/) and [src/services](src/services/) | Input validation, calculations and date handling |
| [tests](tests/) | Automated tests and manual checks |
| [deployment](deployment/) | Setup and deployment notes |

## Documents

- [Software Requirements Specification (Phase 2)](docs/CSAI203_SRS_202400359.pdf)
- [System Design Document (Phase 3)](docs/csai203_phase3_202400359.pdf)
- [Deployment instructions](deployment/README.md)
