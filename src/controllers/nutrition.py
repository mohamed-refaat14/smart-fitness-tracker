from datetime import date, datetime, time, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from src.forms.nutrition import MealForm, SavedFoodForm
from src.models.nutrition import MealEntry, SavedFood
from src.repositories.nutrition import food_repo, meal_repo
from src.services.nutrition_service import (
    calculate_totals,
    copy_meal,
    get_weekly_nutrition,
    weekly_average,
)
from src.services.time_service import TimeService

nutrition_bp = Blueprint("nutrition", __name__)


@nutrition_bp.context_processor
def nutrition_context():
    return {"today": TimeService.get_cairo_date()}


def get_owned_meal(meal_id):
    meal = meal_repo.get(meal_id)
    if meal is None:
        abort(404)

    if not meal.belongs_to(current_user.id):
        abort(403)

    return meal


@nutrition_bp.route("/meals", methods=["GET", "POST"])
@login_required
def meals():
    form = MealForm()

    if form.validate_on_submit():
        meal = MealEntry(
            user_id=current_user.id,
            date_time=TimeService.now_cairo(),
            name=form.name.data,
            meal_type=form.meal_type.data,
            calories=form.calories.data,
            protein=form.protein.data,
            carbohydrates=form.carbohydrates.data,
            fat=form.fat.data,
        )
        meal_repo.save(meal)

        flash("Meal saved.", "success")
        return redirect(url_for("nutrition.meals"))

    selected_date = request.args.get("date", "")
    start = end = None
    day = TimeService.get_cairo_date()
    if selected_date:
        try:
            day = date.fromisoformat(selected_date)
            start = datetime.combine(day, time.min)
            end = start + timedelta(days=1)
        except (ValueError, OverflowError):
            abort(400, description="Choose a valid meal history date.")

    entries = meal_repo.history(current_user.id, start, end)
    return render_template(
        "meals/manage.html",
        form=form,
        entries=entries,
        selected_date=selected_date,
        day=day,
        totals=calculate_totals(m for m in entries if m.date_time.date() == day),
    )


@nutrition_bp.route("/meals/<int:meal_id>/edit", methods=["GET", "POST"])
@login_required
def edit_meal(meal_id):
    meal = get_owned_meal(meal_id)
    form = MealForm(obj=meal)

    if form.validate_on_submit():
        meal.name = form.name.data
        meal.meal_type = form.meal_type.data
        meal.calories = form.calories.data
        meal.protein = form.protein.data
        meal.carbohydrates = form.carbohydrates.data
        meal.fat = form.fat.data

        meal_repo.save(meal)
        flash("Meal updated.", "success")
        return redirect(url_for("nutrition.meals"))

    return render_template("meals/edit.html", form=form, meal=meal)


@nutrition_bp.route("/meals/<int:meal_id>/delete", methods=["POST"])
@login_required
def delete_meal(meal_id):
    meal = get_owned_meal(meal_id)

    meal_repo.delete(meal)

    flash("Meal deleted.", "success")
    return redirect(url_for("nutrition.meals"))


def get_owned_food(food_id):
    food = food_repo.get(food_id)
    if food is None:
        abort(404)

    if not food.belongs_to(current_user.id):
        abort(403)

    return food


def update_food_values(food, form):
    food.name = form.name.data
    food.serving = form.serving.data
    food.calories = form.calories.data
    food.protein = form.protein.data
    food.carbohydrates = form.carbohydrates.data
    food.fat = form.fat.data


@nutrition_bp.route("/foods", methods=["GET", "POST"])
@login_required
def saved_foods():
    form = SavedFoodForm()

    if form.validate_on_submit():
        food = SavedFood(user_id=current_user.id)
        update_food_values(food, form)

        food_repo.save(food)

        flash("Food saved.", "success")
        return redirect(url_for("nutrition.saved_foods"))

    search = request.args.get("q", "").strip()
    foods = food_repo.list_for(current_user.id, search)

    return render_template(
        "meals/saved_foods.html",
        form=form,
        foods=foods,
        search=search,
        editing=None,
    )


@nutrition_bp.route("/foods/<int:food_id>/edit", methods=["GET", "POST"])
@login_required
def edit_food(food_id):
    food = get_owned_food(food_id)
    form = SavedFoodForm(obj=food)

    if form.validate_on_submit():
        update_food_values(food, form)
        food_repo.save(food)

        flash("Food updated.", "success")
        return redirect(url_for("nutrition.saved_foods"))

    return render_template(
        "meals/saved_foods.html",
        form=form,
        foods=[],
        editing=food,
    )


@nutrition_bp.route("/foods/<int:food_id>/delete", methods=["POST"])
@login_required
def delete_food(food_id):
    food = get_owned_food(food_id)

    food_repo.delete(food)

    flash("Food deleted.", "success")
    return redirect(url_for("nutrition.saved_foods"))


@nutrition_bp.route(
    "/meals/from-food/<int:food_id>",
    methods=["GET", "POST"],
)
@login_required
def meal_from_food(food_id):
    food = get_owned_food(food_id)
    form = MealForm(data=food.to_meal_snapshot())

    if form.validate_on_submit():
        meal = MealEntry(
            user_id=current_user.id,
            date_time=TimeService.now_cairo(),
            name=form.name.data,
            meal_type=form.meal_type.data,
            calories=form.calories.data,
            protein=form.protein.data,
            carbohydrates=form.carbohydrates.data,
            fat=form.fat.data,
        )
        meal_repo.save(meal)

        flash("Meal saved from your food.", "success")
        return redirect(url_for("nutrition.meals"))

    return render_template("meals/from_food.html", form=form, food=food)


@nutrition_bp.route("/progress/nutrition")
@login_required
def nutrition_chart():
    nutrients = {
        "calories": "Calories (kcal)",
        "protein": "Protein (g)",
        "carbohydrates": "Carbohydrates (g)",
        "fat": "Fat (g)",
    }

    selected = request.args.get("nutrient", "calories")

    if selected not in nutrients:
        abort(400)

    days = get_weekly_nutrition(current_user.id)
    rows = []

    for day in days:
        value = day[selected]
        incomplete = day["incomplete"].get(selected, False)

        if day["meal_count"] == 0:
            value = None
            status = "No entries"
        elif value is None:
            status = "Unknown — incomplete"
        elif incomplete:
            status = "Incomplete — known values only"
        else:
            status = "Complete"

        rows.append(
            {
                "date": day["date"],
                "value": value,
                "status": status,
                "incomplete": incomplete,
            }
        )

    return render_template(
        "progress/nutrition.html",
        nutrients=nutrients,
        selected=selected,
        rows=rows,
        average=weekly_average(rows),
    )


@nutrition_bp.post("/meals/<int:meal_id>/duplicate")
@login_required
def duplicate_meal(meal_id):
    meal = get_owned_meal(meal_id)
    meal_repo.save(copy_meal(meal, TimeService.now_cairo()))
    flash("Meal copied to today.", "success")
    return redirect(url_for("nutrition.meals"))
