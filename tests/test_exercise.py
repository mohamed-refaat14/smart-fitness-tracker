
from datetime import date, datetime
from pathlib import Path

import pytest
from flask import Flask

from src import create_app, db
from src.models.exercise import Exercise
from src.models.user import User
from src.services.exercise_service import get_weekly_exercise_counts
from src.services.time_service import TimeService

NOW = datetime(2026, 12, 17, 0, 15)
EXERCISE = dict(
    name="Run",
    duration="30",
    calories="200",
    activity_type="cardio",
    notes="",
    date="2026-12-17",
)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(Flask, "auto_find_instance_path", lambda self: str(tmp_path))
    monkeypatch.setattr(TimeService, "now_cairo", staticmethod(lambda: NOW))
    app = create_app()
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database) == tmp_path / "fitness.db"
        db.session.add_all(
            [
                User(
                    id=i,
                    name="Test",
                    email=f"{i}@example.org",
                    password_hash="unused",
                    calorie_goal=600,
                    protein_goal=60,
                )
                for i in (1, 2)
            ]
        )
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture
def client(app):
    client = app.test_client()
    with client.session_transaction() as session:
        session["_user_id"] = "1"
    return client
def test_valid_exercise_is_saved(app, client):
    assert client.post("/exercises/add", data=EXERCISE).status_code == 302
    with app.app_context():
        entry = Exercise.query.one()
        assert entry.name == "Run"
        assert entry.duration_min == 30
        assert entry.calories == 200
        assert entry.activity_type == "cardio"
        assert entry.entry_date == date(2026, 12, 17)


def test_invalid_type_is_rejected(app, client):
    client.post("/exercises/add", data={**EXERCISE, "activity_type": "yoga"})
    with app.app_context():
        assert Exercise.query.count() == 0


def test_past_date_is_accepted(app, client):
    client.post("/exercises/add", data={**EXERCISE, "date": "2026-12-10"})
    with app.app_context():
        assert Exercise.query.one().entry_date == date(2026, 12, 10)


def test_future_date_is_rejected(app, client):
    client.post("/exercises/add", data={**EXERCISE, "date": "2099-01-01"})
    with app.app_context():
        assert Exercise.query.count() == 0


def test_notes_are_optional(app, client):
    body = {k: v for k, v in EXERCISE.items() if k != "notes"}
    client.post("/exercises/add", data=body)
    with app.app_context():
        assert Exercise.query.one().notes in (None, "")


def test_blank_name_is_rejected(app, client):
    client.post("/exercises/add", data={**EXERCISE, "name": ""})
    with app.app_context():
        assert Exercise.query.count() == 0


def test_edit_applies_same_checks(app, client):
    client.post("/exercises/add", data=EXERCISE)
    client.post("/exercises/1/edit", data={**EXERCISE, "activity_type": "yoga"})
    with app.app_context():
        entry = Exercise.query.one()
        assert entry.activity_type == "cardio"
        assert Exercise.query.count() == 1


def test_edit_updates_fields(app, client):
    client.post("/exercises/add", data=EXERCISE)
    client.post(
        "/exercises/1/edit",
        data={**EXERCISE, "activity_type": "strength", "notes": "evening"},
    )
    with app.app_context():
        entry = Exercise.query.one()
        assert entry.activity_type == "strength"
        assert entry.notes == "evening"
        assert entry.entry_date == date(2026, 12, 17)

def test_weekly_counts(app):
    with app.app_context():
        for user, day, name in [
            (1, date(2026, 12, 17), "A"),
            (1, date(2026, 12, 17), "B"),
            (1, date(2026, 12, 14), "C"),
            (2, date(2026, 12, 17), "Other"),
            (1, date(2026, 12, 9), "Outside"),
        ]:
            db.session.add(
                Exercise(
                    user_id=user,
                    name=name,
                    duration_min=30,
                    activity_type="cardio",
                    entry_date=day,
                )
            )
        db.session.commit()
        rows = get_weekly_exercise_counts(1)
        assert len(rows) == 7
        assert [row["count"] for row in rows] == [0, 0, 0, 1, 0, 0, 2]
        assert rows[-1]["date"] == "2026-12-17"


def test_week_includes_first_and_last_day(app):
    with app.app_context():
        for day in (date(2026, 12, 11), date(2026, 12, 17)):
            db.session.add(
                Exercise(
                    user_id=1,
                    name="Run",
                    duration_min=20,
                    activity_type="cardio",
                    entry_date=day,
                )
            )
        db.session.commit()
        rows = get_weekly_exercise_counts(1)
        assert rows[0]["count"] == 1 and rows[-1]["count"] == 1


def test_chart_page_renders(client):
    page = client.get("/progress/exercise")
    assert page.status_code == 200
    assert b"2026-12-17" in page.data


def test_other_account_cannot_edit_or_delete(client):
    client.post("/exercises/add", data=EXERCISE)
    with client.session_transaction() as session:
        session["_user_id"] = "2"
    assert client.post("/exercises/1/edit", data=EXERCISE).status_code == 404
    assert client.post("/exercises/1/delete", data=EXERCISE).status_code == 404


def test_logged_out_is_redirected(app):
    anonymous = app.test_client()
    assert anonymous.get("/exercises").status_code == 302
    assert "/login" in anonymous.get("/progress/exercise").headers["Location"]