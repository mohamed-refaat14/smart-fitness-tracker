from src import db
from src.models.exercise import Exercise
from src.models.nutrition import MealEntry
from src.models.weight import WeightEntry
from src.repositories.user import users


def replace_demo_records(user, records):
    existing = users.by_email(user.email)
    if existing is not None:
        user.id = existing.id
        for model in (MealEntry, Exercise, WeightEntry):
            model.query.filter_by(user_id=existing.id).delete()
        user = db.session.merge(user)
    else:
        db.session.add(user)
    db.session.flush()
    for record in records:
        record.user_id = user.id
        db.session.add(record)
    db.session.commit()
