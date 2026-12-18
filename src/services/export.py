import csv
from io import StringIO

from src.repositories.exercise import exercise_repo
from src.repositories.nutrition import meal_repo
from src.repositories.water import water_repo
from src.repositories.weight import weight_repo


def safe_text(value):
    if value.lstrip().startswith(
        ("=", "+", "-", "@", "＝", "＋", "－", "＠")
    ) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


def export_csv(user_id):
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        [
            "Date",
            "Record",
            "Name",
            "Type",
            "Calories",
            "Protein (g)",
            "Carbs (g)",
            "Fat (g)",
            "Minutes",
            "Water (ml)",
            "Weight (kg)",
        ]
    )
    for meal in meal_repo.history(user_id):
        writer.writerow(
            [
                meal.date_time.isoformat(" "),
                "Meal",
                safe_text(meal.name),
                meal.meal_type,
                meal.calories,
                meal.protein,
                meal.carbohydrates,
                meal.fat,
                "",
                "",
                "",
            ]
        )
    for exercise in exercise_repo.history(user_id):
        writer.writerow(
            [
                exercise.entry_date,
                "Exercise",
                safe_text(exercise.name),
                exercise.activity_type,
                exercise.calories,
                "",
                "",
                "",
                exercise.duration_min,
                "",
                "",
            ]
        )
    for water in water_repo.history(user_id):
        writer.writerow(
            [water.entry_date, "Water", "", "", "", "", "", "", "", water.amount_ml, ""]
        )
    for weight in weight_repo.history(user_id):
        writer.writerow(
            [weight.entry_date, "Weight", "", "", "", "", "", "", "", "", weight.weight]
        )
    return output.getvalue()
