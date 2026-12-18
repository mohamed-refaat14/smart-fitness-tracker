from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from src.forms.goals import GoalsForm
from src.repositories.user import users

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

        users.save(current_user)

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
