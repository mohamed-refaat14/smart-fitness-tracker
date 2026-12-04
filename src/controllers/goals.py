
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from src import db
from src.forms.goals import GoalsForm

goals_bp = Blueprint("goals", __name__)


@goals_bp.route("/goals", methods=["GET", "POST"])
@login_required
def goals():

    form = GoalsForm()

    if form.validate_on_submit():
        current_user.calorie_goal = form.calorie_goal.data
        current_user.protein_goal = form.protein_goal.data
        current_user.carbohydrate_goal = form.carbohydrate_goal.data
        current_user.fat_goal = form.fat_goal.data
        current_user.target_weight = form.target_weight.data

        db.session.commit()

        flash("Goals saved successfully.", "success")
        return redirect(url_for("goals.goals"))

    if form.is_submitted():
        flash("Please correct the entered values.", "error")
    else:
        form.calorie_goal.data = current_user.calorie_goal
        form.protein_goal.data = current_user.protein_goal
        form.carbohydrate_goal.data = current_user.carbohydrate_goal
        form.fat_goal.data = current_user.fat_goal
        form.target_weight.data = current_user.target_weight

    return render_template("goals.html", form=form)
