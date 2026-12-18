from flask_login import UserMixin

from src import db
from src.services.password_adapter import WerkzeugPasswordAdapter

passwords = WerkzeugPasswordAdapter()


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
        self.password_hash = passwords.hash(password)

    def check_password(self, password):
        return passwords.verify(password, self.password_hash)
