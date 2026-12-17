
from datetime import timedelta

from src import create_app, db
from src.models.exercise import Exercise
from src.models.nutrition import MealEntry
from src.models.user import User
from src.models.weight import WeightEntry
from src.services.time_service import TimeService

EMAIL = "demo@example.com"
PASSWORD = "demo1234"

MEALS = [
    ("Oats with milk", "breakfast", 380, 15, 60, 8, 6, 8),
    ("Grilled chicken and rice", "lunch", 640, 45, 70, 14, 6, 14),
    ("Apple", "snack", 95, 0.5, 25, 0.3, 5, 11),
    ("Tuna sandwich", "lunch", 420, 30, 40, 12, 5, 13),
    ("Pasta with tomato sauce", "dinner", 560, 18, 95, 10, 4, 20),
    ("Yoghurt", "snack", 120, 8, 12, 4, 3, 16),
    ("Grilled fish and salad", "dinner", 480, 42, 20, 22, 2, 19),
    ("Banana", "snack", 105, 1, 27, 0.4, 1, 10),
]

EXERCISES = [
    ("Upper body strength", 45, 300, "strength", "Bench and rows", 6),
    ("Running", 30, 320, "cardio", "Easy pace", 5),
    ("Leg day", 50, 340, "strength", "Squats and lunges", 4),
    ("Cycling", 40, 380, "cardio", "", 3),
    ("Core workout", 25, 160, "strength", "", 2),
    ("Walking", 60, 210, "cardio", "Evening walk", 1),
]

WEIGHTS = [
    (82.4, 5),
    (82.1, 4),
    (81.9, 3),
    (81.7, 2),
    (81.6, 1),
    (81.4, 0),
]


def main():
    app = create_app()
    with app.app_context():
        old = User.query.filter_by(email=EMAIL).first()
        if old is not None:
            MealEntry.query.filter_by(user_id=old.id).delete()
            Exercise.query.filter_by(user_id=old.id).delete()
            WeightEntry.query.filter_by(user_id=old.id).delete()
            db.session.delete(old)
            db.session.commit()

        user = User(name="Demo User", email=EMAIL)
        user.set_password(PASSWORD)
        user.calorie_goal = 2200
        user.protein_goal = 140
        user.carbohydrate_goal = 250
        user.fat_goal = 70
        user.target_weight = 78
        db.session.add(user)
        db.session.commit()

        today = TimeService.get_cairo_date()
        now = TimeService.now_cairo()

        for name, kind, kcal, protein, carbs, fat, days, hour in MEALS:
            day = today - timedelta(days=days)
            when = now.replace(
                year=day.year,
                month=day.month,
                day=day.day,
                hour=hour,
                minute=0,
                second=0,
                microsecond=0,
            )
            db.session.add(
                MealEntry(
                    user_id=user.id,
                    name=name,
                    meal_type=kind,
                    calories=kcal,
                    protein=protein,
                    carbohydrates=carbs,
                    fat=fat,
                    date_time=when,
                )
            )

        for name, minutes, kcal, kind, notes, days in EXERCISES:
            db.session.add(
                Exercise(
                    user_id=user.id,
                    name=name,
                    duration_min=minutes,
                    calories=kcal,
                    activity_type=kind,
                    notes=notes or None,
                    entry_date=today - timedelta(days=days),
                )
            )

        for weight, days in WEIGHTS:
            db.session.add(
                WeightEntry(
                    user_id=user.id,
                    weight=weight,
                    entry_date=today - timedelta(days=days),
                )
            )

        db.session.commit()

        print("Demo data ready.")
        print("  login:    " + EMAIL + " / " + PASSWORD)
        print("  meals:    %d" % MealEntry.query.filter_by(user_id=user.id).count())
        print("  exercise: %d" % Exercise.query.filter_by(user_id=user.id).count())
        print("  weights:  %d" % WeightEntry.query.filter_by(user_id=user.id).count())


if __name__ == "__main__":
    main()