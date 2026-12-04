from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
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


@routine_bp.route("/routines/<int:routine_id>/delete", methods=["POST"])
@login_required
def delete_routine(routine_id):
    entry = db.session.get(Routine, routine_id)
    if entry is None or entry.user_id != current_user.id:
        abort(404)
    db.session.delete(entry)
    db.session.commit()
    flash("Routine deleted.", "success")
    return redirect(url_for("routine.routines"))

@routine_bp.route("/routines/<int:routine_id>/edit", methods=["GET", "POST"])
@login_required
def edit_routine(routine_id):
    entry = db.session.get(Routine, routine_id)
    if entry is None or entry.user_id != current_user.id:
        abort(404)

    if request.method == "GET":
        return render_template("routine/edit.html", entry=entry)

    name = request.form.get("name", "").strip()
    instructions = request.form.get("instructions", "").strip()

    if not name:
        flash("Please enter the routine name.", "error")
    elif not instructions:
        flash("Please enter the routine instructions.", "error")
    else:
        entry.name = name
        entry.instructions = instructions
        db.session.commit()
        flash("Routine updated.", "success")
        return redirect(url_for("routine.routines"))

    return redirect(url_for("routine.edit_routine", routine_id=entry.id))