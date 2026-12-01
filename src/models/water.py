from datetime import date, datetime
from src import db

class WaterEntry(db.Model):
    __tablename__="water_entries"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount_ml = db.Column(db.Integer, nullable=False)
    entry_date = db.Column(db.Date, nullable=False, default=date.today)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
