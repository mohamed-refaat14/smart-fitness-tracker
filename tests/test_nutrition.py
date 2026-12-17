"""Member B: nutrition rules and NFR02 checks against an isolated SQLite database."""

from datetime import datetime, timedelta
from pathlib import Path

import pytest
from flask import Flask

from src import create_app, db
from src.forms.nutrition import MealForm, SavedFoodForm
from src.models.nutrition import MealEntry, SavedFood
from src.models.user import User
from src.services.nutrition_service import calculate_totals, get_weekly_nutrition
from src.services.time_service import TimeService

NOW = datetime(2026, 12, 17, 0, 15)
MEAL = dict(name="Rice", calories="200", protein="10", meal_type="lunch")


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Choose the test folder before create_app initializes SQLAlchemy.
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


def test_daily_totals():
    meals = [MealEntry(calories=200, protein=10), MealEntry(calories=300, protein=20)]
    totals = calculate_totals(meals)
    assert (totals["calories"], totals["protein"]) == (500, 30)
    assert not totals["incomplete"]["protein"]


def test_unknown_is_different_from_zero():
    totals = calculate_totals([MealEntry(calories=0, carbohydrates=0)])
    assert totals["carbohydrates"] == 0
    assert not totals["incomplete"]["carbohydrates"]
    assert totals["protein"] is None and totals["incomplete"]["protein"]


def test_partial_totals_keep_known_grams():
    totals = calculate_totals(
        [MealEntry(calories=200, protein=10), MealEntry(calories=300)]
    )
    assert totals["protein"] == 10 and totals["incomplete"]["protein"]


def test_empty_day_has_no_entries():
    totals = calculate_totals([])
    assert totals["meal_count"] == 0
    assert not any(totals["incomplete"].values())


def test_saved_food_snapshot_is_independent():
    food = SavedFood(name="Milk", calories=90, protein=5, fat=0)
    meal = MealEntry(**food.to_meal_snapshot())
    food.calories = 120
    assert (meal.name, meal.calories, meal.protein, meal.fat) == ("Milk", 90, 5, 0)


@pytest.mark.parametrize("value", ["bad", "NaN", "inf", "-1"])
def test_invalid_macros_are_rejected(app, value):
    with app.test_request_context(
        method="POST", data={**MEAL, "fat": value, "serving": "cup"}
    ):
        for form in (MealForm(), SavedFoodForm()):
            assert not form.validate() and form.fat.errors


def test_large_calorie_input_does_not_crash(client):
    response = client.post("/meals", data={**MEAL, "calories": str(2**63)})
    assert response.status_code == 200
    assert b"No meals logged yet" in response.data


def test_meal_history_and_week_boundaries(app, client):
    with app.app_context():
        for user, offset, name in [
            (1, -7, "Past"),
            (1, -6, "First"),
            (1, 0, "Last"),
            (1, 1, "Future"),
            (2, 0, "Private"),
        ]:
            db.session.add(
                MealEntry(
                    user_id=user,
                    date_time=NOW.replace(minute=0) + timedelta(days=offset),
                    name=name,
                    meal_type="lunch",
                    calories=10,
                )
            )
        db.session.commit()
        days = get_weekly_nutrition(1)
        assert [d["meal_count"] for d in days] == [1, 0, 0, 0, 0, 0, 1]
        assert days[-1]["date"] == "2026-12-17"
    page = client.get("/meals?date=2026-12-17").data
    assert b"Last" in page and b"Private" not in page and b"First" not in page
    assert client.get("/meals?date=bad").status_code == 400


def test_saved_food_adjustment_survives_deletion(client, app):
    client.post("/foods", data={**MEAL, "serving": "cup"})
    page = client.get("/meals/from-food/1")
    assert b'value="Rice"' in page.data and b'value="200"' in page.data
    with app.app_context():
        assert MealEntry.query.count() == 0
    client.post("/meals/from-food/1", data={**MEAL, "calories": "250"})
    client.post("/foods/1/edit", data={**MEAL, "serving": "cup", "calories": "450"})
    client.post("/foods/1/delete")
    with app.app_context():
        assert SavedFood.query.count() == 0
        meal = MealEntry.query.one()
        assert meal.calories == 250 and meal.date_time == NOW


def test_edits_preserve_date_and_refresh_chart(client, app):
    client.post("/meals", data=MEAL)
    with app.app_context():
        meal = MealEntry.query.one()
        meal.date_time = NOW - timedelta(days=1)
        db.session.commit()
    client.post("/meals/1/edit", data={**MEAL, "calories": "350"})
    with app.app_context():
        assert MealEntry.query.one().date_time == NOW - timedelta(days=1)
        assert get_weekly_nutrition(1)[-2]["calories"] == 350
    client.post("/meals/1/delete")
    with app.app_context():
        assert get_weekly_nutrition(1)[-2]["meal_count"] == 0


def test_other_account_cannot_change_or_copy_records(client):
    client.post("/meals", data=MEAL)
    client.post("/foods", data={**MEAL, "serving": "cup"})
    with client.session_transaction() as session:
        session["_user_id"] = "2"
    for path in (
        "/meals/1/edit",
        "/meals/1/delete",
        "/foods/1/edit",
        "/foods/1/delete",
        "/meals/from-food/1",
    ):
        assert client.post(path, data=MEAL).status_code == 403
    assert b"Rice" not in client.get("/meals").data


def test_nfr02_dashboard_and_chart(client):
    assert b"No meals logged today" in client.get("/dashboard").data
    client.post("/meals", data=MEAL)
    client.post("/meals", data={**MEAL, "calories": "300", "protein": "20"})
    for amount in (250, 500):
        client.post("/water/add", data={"amount": amount})
    page = client.get("/dashboard").data
    for expected in (
        b"500 / 600 kcal",
        b"100 kcal remaining",
        b"30.0 g",
        b"750 / 2000 ml",
    ):
        assert expected in page
    client.post("/meals", data={**MEAL, "protein": "", "calories": "0"})
    page = client.get("/dashboard").data
    assert b"30.0 g" in page and b"Incomplete (known values only)" in page
    chart = client.get("/progress/nutrition?nutrient=protein").data
    assert b"30.0 g" in chart and b"known values only" in chart
