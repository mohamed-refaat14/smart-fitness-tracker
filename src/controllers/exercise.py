from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from src import db
from src.models.exercise import Exercise

exercise_bp = Blueprint("exercise", __name__)

MAX_DURATION_MIN = 600
MAX_CALORIES = 5000


@exercise_bp.route("/exercises")
@login_required
def exercises():
    entries = (
        Exercise.query.filter_by(user_id=current_user.id)
        .order_by(Exercise.entry_date.desc(), Exercise.created_at.desc())
        .all()
    )
    return render_template("exercise/index.html", entries=entries, today=date.today())


@exercise_bp.route("/exercises/add", methods=["POST"])
@login_required
def add_exercise():
    name = request.form.get("name", "").strip()
    try:
        duration = int(request.form.get("duration", ""))
    except ValueError:
        flash("Duration must be a whole number.", "error")
        return redirect(url_for("exercise.exercises"))

    calories_text = request.form.get("calories", "").strip()
    calories = None
    if calories_text:
        try:
            calories = int(calories_text)
        except ValueError:
            flash("Calories must be a whole number.", "error")
            return redirect(url_for("exercise.exercises"))

    if not name:
        flash("Please enter the exercise name.", "error")
    elif duration <= 0 or duration > MAX_DURATION_MIN:
        flash(f"Duration must be between 1 and {MAX_DURATION_MIN} minutes.", "error")
    elif calories is not None and (calories < 0 or calories > MAX_CALORIES):
        flash(f"Calories must be between 0 and {MAX_CALORIES}.", "error")
    else:
        db.session.add(
            Exercise(
                user_id=current_user.id,
                name=name,
                duration_min=duration,
                calories=calories,
            )
        )
        db.session.commit()
        flash("Exercise logged.", "success")

    return redirect(url_for("exercise.exercises"))


@exercise_bp.route("/exercises/<int:entry_id>/delete", methods=["POST"])
@login_required
def delete_exercise(entry_id):
    entry = db.session.get(Exercise, entry_id)
    if entry is None or entry.user_id != current_user.id:
        abort(404)
    db.session.delete(entry)
    db.session.commit()
    flash("Exercise deleted.", "success")
    return redirect(url_for("exercise.exercises"))

@exercise_bp.route("/exercises/<int:entry_id>/edit", methods=["GET", "POST"])
@login_required
def edit_exercise(entry_id):
    entry = db.session.get(Exercise, entry_id)
    if entry is None or entry.user_id != current_user.id:
        abort(404)

    if request.method == "GET":
        return render_template("exercise/edit.html", entry=entry)

    name = request.form.get("name", "").strip()
    try:
        duration = int(request.form.get("duration", ""))
    except ValueError:
        flash("Duration must be a whole number.", "error")
        return redirect(url_for("exercise.edit_exercise", entry_id=entry.id))

    calories_text = request.form.get("calories", "").strip()
    calories = None
    if calories_text:
        try:
            calories = int(calories_text)
        except ValueError:
            flash("Calories must be a whole number.", "error")
            return redirect(url_for("exercise.edit_exercise", entry_id=entry.id))

    if not name:
        flash("Please enter the exercise name.", "error")
    elif duration <= 0 or duration > MAX_DURATION_MIN:
        flash(f"Duration must be between 1 and {MAX_DURATION_MIN} minutes.", "error")
    elif calories is not None and (calories < 0 or calories > MAX_CALORIES):
        flash(f"Calories must be between 0 and {MAX_CALORIES}.", "error")
    else:
        entry.name = name
        entry.duration_min = duration
        entry.calories = calories
        db.session.commit()
        flash("Exercise updated.", "success")
        return redirect(url_for("exercise.exercises"))

    return redirect(url_for("exercise.edit_exercise", entry_id=entry.id))