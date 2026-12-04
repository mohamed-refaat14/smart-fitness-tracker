import os 
from flask import Flask 
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    app=Flask(__name__)
    app.config["SECRET_KEY"]=os.environ.get("SECRET_KEY", "dev-secret-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///fitness.db"
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in first."
    # models (kol wa7ad yab2a yada5al el imports bat3to hena)
    from src.models.user import User
    from src.models.water import WaterEntry
    from src.models.exercise import Exercise
    from src.models.routine import Routine

    from src.models.nutrition import MealEntry, SavedFood
    
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    #controllers (each member registers their own blueprint here kol wa7ad yab2a yada5al el imports bat3to hena 
    from src.controllers.auth import auth_bp
    from src.controllers.profile import profile_bp
    from src.controllers.water import water_bp
    from src.controllers.exercise import exercise_bp
    from src.controllers.routine import routine_bp
    
    from src.controllers.nutrition import nutrition_bp
    app.register_blueprint(nutrition_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(water_bp)
    app.register_blueprint(exercise_bp)
    app.register_blueprint(routine_bp)

    with app.app_context():
        db.create_all()

    return app