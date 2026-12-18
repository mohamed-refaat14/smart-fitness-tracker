
import os

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from src.config import settings_for

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in first."


@login_manager.user_loader
def load_user(user_id):
    from src.models.user import User

    return db.session.get(User, int(user_id))


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv("APP_CONFIG", "development")

    app = Flask(__name__)
    app.config.from_mapping(settings_for(config_name))
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from src.controllers.auth import auth_bp
    from src.controllers.dashboard import dashboard_bp
    from src.controllers.exercise import exercise_bp
    from src.controllers.goals import goals_bp
    from src.controllers.nutrition import nutrition_bp
    from src.controllers.profile import profile_bp
    from src.controllers.routine import routine_bp
    from src.controllers.water import water_bp
    from src.controllers.weight import weight_bp

    app.register_blueprint(nutrition_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(water_bp)
    app.register_blueprint(exercise_bp)
    app.register_blueprint(routine_bp)
    app.register_blueprint(goals_bp)
    app.register_blueprint(weight_bp)
    app.register_blueprint(dashboard_bp)

    with app.app_context():
        db.create_all()

    return app
