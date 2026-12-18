from datetime import timedelta

from src import create_app
from src.models.exercise import Exercise
from src.models.nutrition import MealEntry
from src.models.user import User
from src.models.weight import WeightEntry
from src.repositories.demo import replace_demo_records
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
        user = User(name="Demo User", email=EMAIL)
        user.set_password(PASSWORD)
        user.calorie_goal = 2200
        user.protein_goal = 140
        user.carbohydrate_goal = 250
        user.fat_goal = 70
        user.target_weight = 78
        records = []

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
            records.append(
                MealEntry(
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
            records.append(
                Exercise(
                    name=name,
                    duration_min=minutes,
                    calories=kcal,
                    activity_type=kind,
                    notes=notes or None,
                    entry_date=today - timedelta(days=days),
                )
            )

        for weight, days in WEIGHTS:
            records.append(
                WeightEntry(
                    weight=weight,
                    entry_date=today - timedelta(days=days),
                )
            )

        replace_demo_records(user, records)

        print("Demo data ready.")
        print("  login:    " + EMAIL + " / " + PASSWORD)
        print("  meals:    %d" % len(MEALS))
        print("  exercise: %d" % len(EXERCISES))
        print("  weights:  %d" % len(WEIGHTS))


if __name__ == "__main__":
    main()
