from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from src import db
from src.models.routine import Routine

routine_bp = Blueprint("routine", __name__)


@routine_bp.route("/routines")
@login_required
def routines():
    entries = (
        Routine.query.filter_by(user_id=current_user.id)
        .order_by(Routine.created_at.desc())
        .all()
    )
    return render_template("routine/index.html", entries=entries)


@routine_bp.route("/routines/add", methods=["POST"])
@login_required
def add_routine():
    name = request.form.get("name", "").strip()
    instructions = request.form.get("instructions", "").strip()

    if not name:
        flash("Please enter the routine name.", "error")
    elif not instructions:
        flash("Please enter the routine instructions.", "error")
    else:
        db.session.add(
            Routine(
                user_id=current_user.id,
                name=name,
                instructions=instructions,
            )
        )
        db.session.commit()
        flash("Routine added.", "success")

    return redirect(url_for("routine.routines"))