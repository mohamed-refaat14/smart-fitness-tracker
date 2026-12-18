import os


def settings_for(name):
    if name == "testing":
        return {
            "TESTING": True,
            "SECRET_KEY": "test-only",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        }

    if name not in ("development", "production"):
        raise ValueError(f"Unknown app configuration: {name}")

    key = os.getenv("SECRET_KEY", "").strip()
    if name == "production" and key in (
        "",
        "dev-secret-change-me",
        "dev-secret-key-change-me",
        "replace-with-your-own-random-key",
    ):
        raise RuntimeError("Set a private SECRET_KEY for production.")

    return {
        "SECRET_KEY": key or "dev-secret-change-me",
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL") or "sqlite:///fitness.db",
        "DEBUG": False,
        "TESTING": False,
        "SESSION_COOKIE_SECURE": name == "production",
    }
