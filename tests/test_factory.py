import pytest

from src import create_app, db
from src.models.user import User


def test_test_apps_have_separate_databases(monkeypatch, tmp_path):
    real_db = tmp_path / "real.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{real_db}")
    first = create_app("testing")
    second = create_app("testing")
    with first.app_context():
        db.session.add(User(name="A", email="a@example.com", password_hash="unused"))
        db.session.commit()
    with second.app_context():
        assert User.query.count() == 0
    with first.app_context():
        assert User.query.count() == 1
    assert not real_db.exists()


def test_environment_selects_testing(monkeypatch):
    monkeypatch.setenv("APP_CONFIG", "testing")
    app = create_app()
    assert app.testing
    assert app.test_client().get("/login").status_code == 200


def test_production_needs_secret(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app("production")


def test_production_uses_secure_cookies(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "only-for-this-test")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    app = create_app("production")
    assert not app.debug and not app.testing
    assert app.config["SESSION_COOKIE_SECURE"]


def test_development_keeps_records(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'dev.db'}")
    monkeypatch.delenv("APP_CONFIG", raising=False)
    with create_app().app_context():
        db.session.add(User(name="A", email="a@example.com", password_hash="unused"))
        db.session.commit()
    with create_app("development").app_context():
        assert User.query.count() == 1


def test_unknown_config():
    with pytest.raises(ValueError):
        create_app("typo")
