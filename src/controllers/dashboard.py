from datetime import date, datetime, time, timedelta

from flask import Blueprint, Response, render_template
from flask_login import current_user, login_required

from src.repositories.nutrition import meal_repo
from src.repositories.water import water_repo
from src.services.export import export_csv
from src.services.nutrition_service import calculate_totals
from src.services.progress import DailyGoal, progress_percent
from src.services.time_service import TimeService

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def dashboard():

    today = TimeService.get_cairo_date()

    start_of_day = datetime.combine(today, time.min)
    end_of_day = start_of_day + timedelta(days=1)
    meals = meal_repo.history(current_user.id, start_of_day, end_of_day)
    water_entries = water_repo.on_date(current_user.id, date.today())

    totals = calculate_totals(meals)
    calories = totals["calories"]
    protein = totals["protein"]
    carbohydrates = totals["carbohydrates"]
    fat = totals["fat"]

    water_total = sum(entry.amount_ml for entry in water_entries)

    daily = DailyGoal()

    return render_template(
        "dashboard.html",
        meal_count=totals["meal_count"],
        incomplete=totals["incomplete"],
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
        calorie_percent=progress_percent(calories, current_user.calorie_goal, daily),
        protein_percent=progress_percent(protein, current_user.protein_goal, daily),
        carbs_percent=progress_percent(
            carbohydrates, current_user.carbohydrate_goal, daily
        ),
        fat_percent=progress_percent(fat, current_user.fat_goal, daily),
        water_percent=progress_percent(water_total, current_user.water_goal_ml, daily),
    )


@dashboard_bp.get("/dashboard/export.csv")
@login_required
def download_records():
    return Response(
        export_csv(current_user.id),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=fitness-records.csv",
            "Cache-Control": "private, no-store",
        },
    )
