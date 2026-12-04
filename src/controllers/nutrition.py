from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from src import db
from src.forms.nutrition import MealForm
from src.models.nutrition import MealEntry
from src.services.time_service import TimeService

nutrition_bp = Blueprint("nutrition", __name__)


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