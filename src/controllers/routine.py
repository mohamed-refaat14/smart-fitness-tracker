from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from src.models.routine import Routine
from src.repositories.routine import routine_repo

routine_bp = Blueprint("routine", __name__)


@routine_bp.route("/routines")
@login_required
def routines():
    entries = routine_repo.list_for(current_user.id)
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
        routine_repo.save(
            Routine(
                user_id=current_user.id,
                name=name,
                instructions=instructions,
            )
        )

        flash("Routine added.", "success")

    return redirect(url_for("routine.routines"))


@routine_bp.route("/routines/<int:routine_id>/delete", methods=["POST"])
@login_required
def delete_routine(routine_id):
    entry = routine_repo.get_owned(current_user.id, routine_id)
    if entry is None:
        abort(404)
    routine_repo.delete(entry)
    flash("Routine deleted.", "success")
    return redirect(url_for("routine.routines"))


@routine_bp.route("/routines/<int:routine_id>/edit", methods=["GET", "POST"])
@login_required
def edit_routine(routine_id):
    entry = routine_repo.get_owned(current_user.id, routine_id)
    if entry is None:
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
        routine_repo.save(entry)
        flash("Routine updated.", "success")
        return redirect(url_for("routine.routines"))

    return redirect(url_for("routine.edit_routine", routine_id=entry.id))
