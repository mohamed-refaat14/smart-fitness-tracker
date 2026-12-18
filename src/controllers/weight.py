from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from src.models.weight import WeightEntry
from src.repositories.weight import weight_repo

weight_bp = Blueprint("weight", __name__)


@weight_bp.route("/weight", methods=["GET", "POST"])
@login_required
def weight():

    if request.method == "POST":
        weight_value = request.form.get("weight", type=float)

        try:
            entry_date_value = request.form.get("entry_date")
            entry_date = (
                date.fromisoformat(entry_date_value) if entry_date_value else None
            )
        except ValueError:
            entry_date = None

        if weight_value is None or weight_value <= 0:
            flash("Please enter a valid weight.", "error")
            return redirect(url_for("weight.weight"))

        if entry_date is None:
            flash("Please enter a valid date.", "error")
            return redirect(url_for("weight.weight"))

        if entry_date > date.today():
            flash("Weight date cannot be in the future.", "error")
            return redirect(url_for("weight.weight"))

        existing_entry = weight_repo.on_date(current_user.id, entry_date)

        if existing_entry:
            flash("You already recorded your weight for this date.", "error")
            return redirect(url_for("weight.weight"))

        entry = WeightEntry(
            user_id=current_user.id, weight=weight_value, entry_date=entry_date
        )

        weight_repo.save(entry)

        flash("Weight recorded successfully.", "success")
        return redirect(url_for("weight.weight"))

    entries = weight_repo.history(current_user.id)

    return render_template("weight.html", entries=entries)


@weight_bp.route("/weight/edit/<int:entry_id>", methods=["POST"])
@login_required
def edit_weight(entry_id):

    entry = weight_repo.get_owned(current_user.id, entry_id)
    if entry is None:
        abort(404)

    weight_value = request.form.get("weight", type=float)

    if weight_value is None or weight_value <= 0:
        flash("Please enter a valid weight.", "error")
        return redirect(url_for("weight.weight"))

    entry.weight = weight_value

    weight_repo.save(entry)

    flash("Weight updated successfully.", "success")
    return redirect(url_for("weight.weight"))


@weight_bp.route("/weight/delete/<int:entry_id>", methods=["POST"])
@login_required
def delete_weight(entry_id):

    entry = weight_repo.get_owned(current_user.id, entry_id)
    if entry is None:
        abort(404)

    weight_repo.delete(entry)

    flash("Weight deleted successfully.", "success")
    return redirect(url_for("weight.weight"))


@weight_bp.route("/weight/progress")
@login_required
def weight_progress():

    entries = weight_repo.history(current_user.id, newest_first=False)

    current_weight = entries[-1].weight if entries else None
    starting_weight = entries[0].weight if entries else None
    target_weight = current_user.target_weight

    remaining_weight = None
    progress_percent = None

    if current_weight is not None and target_weight is not None:
        remaining_weight = abs(current_weight - target_weight)

        if starting_weight == target_weight:
            progress_percent = 100 if current_weight == target_weight else 0
        else:
            progress_percent = (
                (current_weight - starting_weight) / (target_weight - starting_weight)
            ) * 100

            progress_percent = max(0, min(100, progress_percent))

    chart_labels = [entry.entry_date.strftime("%Y-%m-%d") for entry in entries]

    chart_weights = [entry.weight for entry in entries]

    return render_template(
        "weight_progress.html",
        entries=entries,
        current_weight=current_weight,
        starting_weight=starting_weight,
        target_weight=target_weight,
        remaining_weight=remaining_weight,
        progress_percent=progress_percent,
        chart_labels=chart_labels,
        chart_weights=chart_weights,
    )
