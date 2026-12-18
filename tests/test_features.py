import csv
from datetime import datetime
from io import StringIO

import pytest

from src import create_app
from src.models.nutrition import MealEntry
from src.models.user import User
from src.repositories.nutrition import meal_repo
from src.repositories.user import users
from src.services.export import safe_text
from src.services.nutrition_service import copy_meal, weekly_average
from src.services.time_service import TimeService


@pytest.fixture
def accounts():
    app = create_app("testing")
    app.config["WTF_CSRF_ENABLED"] = False
    clients = []
    for i in (1, 2):
        with app.app_context():
            users.save(
                User(
                    id=i, name="User", email=f"{i}@example.org", password_hash="unused"
                )
            )
        client = app.test_client()
        with client.session_transaction() as session:
            session["_user_id"] = str(i)
        clients.append(client)
    return clients


def test_average_counts_zero_but_not_incomplete_days():
    rows = [
        {"value": 0, "incomplete": False},
        {"value": 20, "incomplete": False},
        {"value": 80, "incomplete": True},
        {"value": None, "incomplete": False},
    ]
    assert weekly_average(rows) == 10


def test_no_average_without_complete_days():
    assert weekly_average([{"value": 30, "incomplete": True}]) is None


def test_copy_preserves_known_zero_and_unknown_macro():
    meal = MealEntry(
        user_id=1,
        meal_id=3,
        protein=0,
        fat=None,
        calories=500,
        name="Rice",
        meal_type="lunch",
    )
    now = datetime(2026, 12, 10)
    copied = copy_meal(meal, now)
    assert copied.meal_id is None and copied.date_time == now
    assert copied.protein == 0 and copied.fat is None
    copied.name = "New"
    assert meal.name == "Rice"


def test_formula_names_are_escaped():
    assert safe_text(" =2+2") == "' =2+2"
    assert safe_text("Rice, beans") == "Rice, beans"


def test_private_search(accounts):
    first, second = accounts
    for client, name in [
        (first, "Greek Yogurt"),
        (first, "Soy milk"),
        (second, "Greek salad"),
    ]:
        assert (
            client.post(
                "/foods", data=dict(name=name, serving="cup", calories=100)
            ).status_code
            == 302
        )
    result = first.get("/foods?q=gReEk").data
    assert (
        b"Greek Yogurt" in result
        and b"Soy milk" not in result
        and b"Greek salad" not in result
    )
    assert b"No matching foods" in first.get("/foods?q=%25").data


def test_copy_to_today_and_average(accounts):
    first, second = accounts
    with first.application.app_context():
        meal_repo.save(
            MealEntry(
                user_id=1,
                name="Rice",
                calories=300,
                meal_type="lunch",
                date_time=datetime(2020, 1, 1),
            )
        )
    url = "/meals/1/duplicate"
    assert second.post(url).status_code == 403
    assert first.get(url).status_code == 405
    assert first.post(url).status_code == 302
    with first.application.app_context():
        new, old = meal_repo.history(1)
        assert new.date_time.date() == TimeService.get_cairo_date()
        assert old.date_time.year == 2020
    assert b"Copy to today" in first.get("/meals").data
    assert b"Daily average: 300.0 kcal" in first.get("/progress/nutrition").data


def test_filter_exercise(accounts):
    first, second = accounts
    for client, name, kind in [
        (first, "Long walk", "cardio"),
        (first, "Heavy squats", "strength"),
        (second, "Private ride", "cardio"),
    ]:
        client.post(
            "/exercises/add", data=dict(name=name, activity_type=kind, duration=30)
        )
    result = first.get("/exercises?type=cardio").data
    assert (
        b"Long walk" in result
        and b"Heavy squats" not in result
        and b"Private ride" not in result
    )
    assert first.get("/exercises?type=invalid").status_code == 400


def test_private_csv(accounts):
    first, second = accounts
    url = "/dashboard/export.csv"
    assert first.application.test_client().get(url).status_code == 302
    first.post("/meals", data=dict(name="Rice, beans", calories=200, meal_type="lunch"))
    first.post("/water/add", data=dict(amount=250))
    first.post(
        "/exercises/add", data=dict(name="Walk", duration=20, activity_type="cardio")
    )
    first.post("/weight", data=dict(weight=80, entry_date="2025-01-01"))
    response = first.get(url)
    assert (
        response.mimetype == "text/csv"
        and "attachment" in response.headers["Content-Disposition"]
    )
    rows = list(csv.DictReader(StringIO(response.get_data(as_text=True))))
    assert [r["Record"] for r in rows] == ["Meal", "Exercise", "Water", "Weight"]
    assert rows[0]["Name"] == "Rice, beans"
    assert not list(csv.DictReader(StringIO(second.get(url).get_data(as_text=True))))
