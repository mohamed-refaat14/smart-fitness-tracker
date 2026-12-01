from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from sqlalchemy import func

from src import db
from src.models.water import WaterEntry

water_bp = Blueprint("water", __name__)

MAX_WATER_ENTRY_ML = 5000
MIN_GOAL_ML = 500
MAX_GOAL_ML = 10000


@water_bp.route("/water")
@login_required
def water():
    today = date.today()
    entries = (
        WaterEntry.query.filter_by(user_id=current_user.id, entry_date=today)
        .order_by(WaterEntry.created_at.desc())
        .all()
    )
    total = sum(e.amount_ml for e in entries)
    goal = current_user.water_goal_ml
    percent = min(round(total / goal * 100), 100)

    return render_template(
        "water/index.html", entries=entries, total=total, goal=goal, percent=percent
    )


@water_bp.route("/water/add", methods=["POST"])
@login_required
def add_water():
    try:
        amount = int(request.form.get("amount", ""))
    except ValueError:
        flash("Please enter a whole number.", "error")
        return redirect(url_for("water.water"))

    if amount <= 0:
        flash("Amount must be greater than zero.", "error")
    elif amount > MAX_WATER_ENTRY_ML:
        flash(f"Amount cannot be more than {MAX_WATER_ENTRY_ML} ml.", "error")
    else:
        db.session.add(WaterEntry(user_id=current_user.id, amount_ml=amount))
        db.session.commit()
        flash(f"Added {amount} ml.", "success")

    return redirect(url_for("water.water"))


@water_bp.route("/water/<int:entry_id>/delete", methods=["POST"])
@login_required
def delete_water(entry_id):
    entry = db.session.get(WaterEntry, entry_id)
    if entry is None or entry.user_id != current_user.id:
        abort(404)
    db.session.delete(entry)
    db.session.commit()
    flash("Entry deleted.", "success")
    return redirect(url_for("water.water"))


@water_bp.route("/water/goal", methods=["POST"])
@login_required
def set_goal():
    try:
        goal = int(request.form.get("goal", ""))
    except ValueError:
        flash("Please enter a whole number.", "error")
        return redirect(url_for("water.water"))

    if goal < MIN_GOAL_ML or goal > MAX_GOAL_ML:
        flash(f"Goal must be between {MIN_GOAL_ML} and {MAX_GOAL_ML} ml.", "error")
    else:
        current_user.water_goal_ml = goal
        db.session.commit()
        flash("Daily goal updated.", "success")

    return redirect(url_for("water.water"))