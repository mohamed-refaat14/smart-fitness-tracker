from datetime import date, timedelta

import pytest
from werkzeug.security import check_password_hash, generate_password_hash

from src import create_app
from src.models.user import User
from src.repositories.user import users
from src.services.progress import DailyGoal, WeightGoal, progress_percent


def test_existing_passwords_still_work():
    user = User(password_hash=generate_password_hash("existing-password"))
    assert user.check_password("existing-password")
    assert not user.check_password("wrong-password")


def test_new_passwords_use_compatible_hashes():
    user = User()
    user.set_password("new-password")
    assert user.password_hash != "new-password"
    assert check_password_hash(user.password_hash, "new-password")


@pytest.mark.parametrize(
    "current,target,expected",
    [
        (750, 2000, 37.5),
        (1, 3, 33.3),
        (150, 100, 100),
        (None, 120, None),
        (50, 0, None),
    ],
)
def test_daily_progress(current, target, expected):
    assert progress_percent(current, target, DailyGoal()) == expected


@pytest.mark.parametrize(
    "start,current,target,expected",
    [
        (90, 85, 80, 50),
        (70, 75, 80, 50),
        (90, 92, 80, 0),
        (90, 75, 80, 100),
        (80, 80, 80, 100),
        (80, 82, 80, 0),
    ],
)
def test_weight_progress(start, current, target, expected):
    assert progress_percent(current, target, WeightGoal(start)) == expected


def test_weight_page_uses_the_first_reading_as_the_start():
    app = create_app("testing")
    app.config["WTF_CSRF_ENABLED"] = False
    with app.app_context():
        user = User(name="Test", email="test@example.org", target_weight=80)
        user.set_password("example-password")
        users.save(user)
    client = app.test_client()
    client.post(
        "/login", data={"email": "test@example.org", "password": "example-password"}
    )
    for days, weight in [(0, 85), (1, 90)]:
        day = date.today() - timedelta(days=days)
        client.post("/weight", data={"entry_date": day.isoformat(), "weight": weight})
    page = client.get("/weight/progress")
    assert page.status_code == 200
    assert b"Progress: 50.0%" in page.data
