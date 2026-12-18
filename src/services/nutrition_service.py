from datetime import datetime, time, timedelta

from src.models.nutrition import MealEntry
from src.repositories.nutrition import meal_repo
from src.services.time_service import TimeService


def calculate_totals(meals):
    meals = list(meals)
    totals = {
        "meal_count": len(meals),
        "calories": sum(meal.calories for meal in meals),
        "incomplete": {},
    }

    for nutrient in ("protein", "carbohydrates", "fat"):
        values = [getattr(meal, nutrient) for meal in meals]
        known_values = [value for value in values if value is not None]

        totals[nutrient] = sum(known_values) if known_values else None
        totals["incomplete"][nutrient] = any(value is None for value in values)

    return totals


def get_weekly_nutrition(user_id):
    today = TimeService.get_cairo_date()
    start_date = today - timedelta(days=6)

    start_time = datetime.combine(start_date, time.min)
    end_time = datetime.combine(today + timedelta(days=1), time.min)

    meals = meal_repo.history(user_id, start_time, end_time)

    meals_by_date = {start_date + timedelta(days=offset): [] for offset in range(7)}

    for meal in meals:
        meals_by_date[meal.date_time.date()].append(meal)

    days = []

    for day, daily_meals in meals_by_date.items():
        totals = calculate_totals(daily_meals)
        days.append(
            {
                "date": day.isoformat(),
                **totals,
            }
        )

    return days


def copy_meal(meal, now):
    return MealEntry(
        user_id=meal.user_id,
        date_time=now,
        name=meal.name,
        meal_type=meal.meal_type,
        calories=meal.calories,
        protein=meal.protein,
        carbohydrates=meal.carbohydrates,
        fat=meal.fat,
    )


def weekly_average(rows):
    values = [
        r["value"] for r in rows if r["value"] is not None and not r["incomplete"]
    ]
    if not values:
        return None
    return round(sum(values) / len(values), 1)
