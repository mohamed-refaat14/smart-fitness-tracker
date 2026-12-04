
from datetime import date, datetime, time

from flask import Blueprint, render_template
from flask_login import login_required, current_user

from src.models.nutrition import MealEntry
from src.models.water import WaterEntry


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def dashboard():

    today = date.today()

    start_of_day = datetime.combine(today, time.min)
    end_of_day = datetime.combine(today, time.max)

    meals = MealEntry.query.filter(
        MealEntry.user_id == current_user.id,
        MealEntry.date_time >= start_of_day,
        MealEntry.date_time <= end_of_day
    ).all()

    water_entries = WaterEntry.query.filter_by(
        user_id=current_user.id,
        entry_date=today
    ).all()

    calories = sum(meal.calories for meal in meals)

    protein_complete = all(meal.protein is not None for meal in meals)
    carbs_complete = all(meal.carbohydrates is not None for meal in meals)
    fat_complete = all(meal.fat is not None for meal in meals)

    protein = sum(meal.protein or 0 for meal in meals) if protein_complete else None
    carbohydrates = sum(meal.carbohydrates or 0 for meal in meals) if carbs_complete else None
    fat = sum(meal.fat or 0 for meal in meals) if fat_complete else None

    water_total = sum(entry.amount_ml for entry in water_entries)

    def calculate_percent(value, goal):
        if value is None or not goal:
            return None
        return min(round(value / goal * 100, 1), 100)

    return render_template(
        "dashboard.html",
        calories=calories,
        protein=protein,
        carbohydrates=carbohydrates,
        fat=fat,
        water_total=water_total,
        calorie_goal=current_user.calorie_goal,
        protein_goal=current_user.protein_goal,
        carbohydrate_goal=current_user.carbohydrate_goal,
        fat_goal=current_user.fat_goal,
        water_goal=current_user.water_goal_ml,
        calorie_percent=calculate_percent(calories, current_user.calorie_goal),
        protein_percent=calculate_percent(protein, current_user.protein_goal),
        carbs_percent=calculate_percent(carbohydrates, current_user.carbohydrate_goal),
        fat_percent=calculate_percent(fat, current_user.fat_goal),
        water_percent=calculate_percent(water_total, current_user.water_goal_ml)
    )
