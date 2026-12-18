from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from src.models.exercise import Exercise
from src.repositories.exercise import exercise_repo
from src.services.exercise_service import get_weekly_exercise_counts

exercise_bp = Blueprint("exercise", __name__)

MAX_DURATION_MIN = 600
MAX_CALORIES = 5000
ACTIVITY_TYPES = ("strength", "cardio", "other")


def read_exercise_form():
    values = {
        "name": request.form.get("name", "").strip(),
        "duration_min": None,
        "calories": None,
        "activity_type": request.form.get("activity_type", "").strip(),
        "notes": request.form.get("notes", "").strip() or None,
        "entry_date": None,
    }

    try:
        values["duration_min"] = int(request.form.get("duration", ""))
    except ValueError:
        return None, "Duration must be a whole number."

    calories_text = request.form.get("calories", "").strip()
    if calories_text:
        try:
            values["calories"] = int(calories_text)
        except ValueError:
            return None, "Calories must be a whole number."

    date_text = request.form.get("date", "").strip()
    if date_text:
        try:
            values["entry_date"] = date.fromisoformat(date_text)
        except ValueError:
            return None, "Please enter a valid date."
    else:
        values["entry_date"] = date.today()

    if not values["name"]:
        return None, "Please enter the exercise name."
    if values["duration_min"] <= 0 or values["duration_min"] > MAX_DURATION_MIN:
        return None, f"Duration must be between 1 and {MAX_DURATION_MIN} minutes."
    if values["calories"] is not None and (
        values["calories"] < 0 or values["calories"] > MAX_CALORIES
    ):
        return None, f"Calories must be between 0 and {MAX_CALORIES}."
    if values["activity_type"] not in ACTIVITY_TYPES:
        return None, "Please choose a valid activity type."
    if values["entry_date"] > date.today():
        return None, "The date cannot be in the future."

    return values, None


@exercise_bp.route("/exercises")
@login_required
def exercises():
    activity = request.args.get("type", "")
    if activity and activity not in ACTIVITY_TYPES:
        abort(400)
    entries = exercise_repo.history(current_user.id, activity)
    return render_template(
        "exercise/index.html",
        entries=entries,
        today=date.today(),
        activity=activity,
        types=ACTIVITY_TYPES,
    )


@exercise_bp.route("/exercises/add", methods=["POST"])
@login_required
def add_exercise():
    values, error = read_exercise_form()

    if error:
        flash(error, "error")
    else:
        exercise_repo.save(Exercise(user_id=current_user.id, **values))

        flash("Exercise logged.", "success")

    return redirect(url_for("exercise.exercises"))


@exercise_bp.route("/exercises/<int:entry_id>/delete", methods=["POST"])
@login_required
def delete_exercise(entry_id):
    entry = exercise_repo.get_owned(current_user.id, entry_id)
    if entry is None:
        abort(404)
    exercise_repo.delete(entry)
    flash("Exercise deleted.", "success")
    return redirect(url_for("exercise.exercises"))


@exercise_bp.route("/exercises/<int:entry_id>/edit", methods=["GET", "POST"])
@login_required
def edit_exercise(entry_id):
    entry = exercise_repo.get_owned(current_user.id, entry_id)
    if entry is None:
        abort(404)

    if request.method == "GET":
        return render_template("exercise/edit.html", entry=entry, today=date.today())

    values, error = read_exercise_form()

    if error:
        flash(error, "error")
        return redirect(url_for("exercise.edit_exercise", entry_id=entry.id))

    for field, value in values.items():
        setattr(entry, field, value)
    exercise_repo.save(entry)
    flash("Exercise updated.", "success")
    return redirect(url_for("exercise.exercises"))


@exercise_bp.route("/progress/exercise")
@login_required
def exercise_chart():
    rows = get_weekly_exercise_counts(current_user.id)
    return render_template("progress/exercise.html", rows=rows)
