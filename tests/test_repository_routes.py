from datetime import date

import pytest

from src import create_app
from src.repositories.routine import routine_repo
from src.repositories.user import users
from src.repositories.water import water_repo
from src.repositories.weight import weight_repo


def sign_in(client, email):
    credentials = dict(email=email, password="testing123")
    response = client.post(
        "/register", data=dict(name="Test", confirm="testing123", **credentials)
    )
    assert response.status_code == 302
    assert client.post("/login", data=credentials).status_code == 302
    assert client.get("/dashboard").status_code == 200


@pytest.fixture
def client():
    app = create_app("testing")
    app.config["WTF_CSRF_ENABLED"] = False
    client = app.test_client()
    sign_in(client, "first@example.org")
    return client


def test_account_settings_persist(client):
    assert client.post("/profile", data={"name": "Sam"}).status_code == 302
    assert client.post("/goals", data={"calorie_goal": 2100}).status_code == 302
    assert client.post("/water/goal", data={"goal": 2500}).status_code == 302
    with client.application.app_context():
        user = users.by_email("first@example.org")
        assert (user.name, user.calorie_goal, user.water_goal_ml) == ("Sam", 2100, 2500)


def test_water_totals_after_delete(client):
    today = date.today()
    for amount in (250, 500):
        assert client.post("/water/add", data={"amount": amount}).status_code == 302
    assert client.get("/water").status_code == 200
    with client.application.app_context():
        assert water_repo.daily_totals(1, today, today) == {today: 750}
    assert client.post("/water/1/delete").status_code == 302
    with client.application.app_context():
        assert water_repo.daily_totals(1, today, today) == {today: 500}


def test_weight_history_and_progress(client):
    today = date.today()
    for weight in (80, 90):
        client.post("/weight", data={"weight": weight, "entry_date": today.isoformat()})
    with client.application.app_context():
        assert [w.weight for w in weight_repo.history(1)] == [80]
    client.post("/weight/edit/1", data={"weight": 75})
    assert client.get("/weight/progress").status_code == 200
    with client.application.app_context():
        assert weight_repo.on_date(1, today).weight == 75
    client.post("/weight/delete/1")
    with client.application.app_context():
        assert weight_repo.history(1) == []


def test_routine_changes(client):
    client.post("/routines/add", data=dict(name="Morning", instructions="Walk"))
    assert client.get("/routines/1/edit").status_code == 200
    client.post("/routines/1/edit", data=dict(name="Evening", instructions="Run"))
    assert b"Evening" in client.get("/routines").data
    client.post("/routines/1/delete")
    with client.application.app_context():
        assert routine_repo.list_for(1) == []


def test_another_account_cannot_change_records(client):
    client.post("/water/add", data={"amount": 250})
    client.post("/weight", data={"weight": 75, "entry_date": date.today().isoformat()})
    client.post("/routines/add", data=dict(name="Morning", instructions="Walk"))
    other = client.application.test_client()
    sign_in(other, "second@example.org")
    assert other.post("/weight/edit/1", data={"weight": 85}).status_code == 404
    for path in ("/water/1/delete", "/weight/delete/1", "/routines/1/delete"):
        assert other.post(path).status_code == 404
    with client.application.app_context():
        assert weight_repo.get_owned(1, 1).weight == 75
        assert water_repo.get_owned(1, 1).amount_ml == 250
        assert routine_repo.get_owned(1, 1).instructions == "Walk"


def test_reseeding_keeps_other_accounts_and_does_not_duplicate_records(
    tmp_path, monkeypatch
):
    from seed_demo import EMAIL, main
    from src.repositories.exercise import exercise_repo
    from src.repositories.nutrition import meal_repo

    monkeypatch.setenv("APP_CONFIG", "development")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'sample.db'}")
    app = create_app()
    app.config["WTF_CSRF_ENABLED"] = False
    client = app.test_client()
    sign_in(client, "real@example.org")
    client.post("/weight", data={"weight": 77, "entry_date": date.today().isoformat()})
    main()
    main()
    with app.app_context():
        demo = users.by_email(EMAIL)
        assert len(meal_repo.history(demo.id)) == 8
        assert len(exercise_repo.history(demo.id)) == 6
        assert len(weight_repo.history(demo.id)) == 6
        assert (
            weight_repo.history(users.by_email("real@example.org").id)[0].weight == 77
        )
