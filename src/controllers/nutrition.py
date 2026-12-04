from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from src import db
from src.forms.nutrition import MealForm
from src.models.nutrition import MealEntry
from src.services.time_service import TimeService

nutrition_bp = Blueprint("nutrition", __name__)


def get_owned_meal(meal_id):
    meal = db.get_or_404(MealEntry, meal_id)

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
        db.session.add(meal)
        db.session.commit()

        flash("Meal saved.", "success")
        return redirect(url_for("nutrition.meals"))

    entries = (
        MealEntry.query.filter_by(user_id=current_user.id)
        .order_by(MealEntry.date_time.desc(), MealEntry.meal_id.desc())
        .all()
    )

    return render_template("meals/manage.html", form=form, entries=entries)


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

        db.session.commit()
        flash("Meal updated.", "success")
        return redirect(url_for("nutrition.meals"))

    return render_template("meals/edit.html", form=form, meal=meal)


@nutrition_bp.route("/meals/<int:meal_id>/delete", methods=["POST"])
@login_required
def delete_meal(meal_id):
    meal = get_owned_meal(meal_id)

    db.session.delete(meal)
    db.session.commit()

    flash("Meal deleted.", "success")
    return redirect(url_for("nutrition.meals"))