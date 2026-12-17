from datetime import date, datetime
from src import db


class Exercise(db.Model):
    __tablename__ = "exercises"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    duration_min = db.Column(db.Integer, nullable=False)
    calories = db.Column(db.Integer, nullable=True)
    activity_type = db.Column(db.String(20), nullable=False, default="other")
    notes = db.Column(db.Text, nullable=True)
    entry_date = db.Column(db.Date, nullable=False, default=date.today)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)