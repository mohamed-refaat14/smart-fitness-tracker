
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from src import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    water_goal_ml = db.Column(db.Integer, nullable=False, default=2000)

    calorie_goal = db.Column(db.Integer, nullable=True)
    protein_goal = db.Column(db.Float, nullable=True)
    carbohydrate_goal = db.Column(db.Float, nullable=True)
    fat_goal = db.Column(db.Float, nullable=True)
    target_weight = db.Column(db.Float, nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
