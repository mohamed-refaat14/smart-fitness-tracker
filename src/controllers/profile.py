from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from src import db

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()

        if not name:
            flash("Name cannot be empty.", "error")
        else:
            current_user.name = name
            db.session.commit()
            flash("Profile updated.", "success")
            return redirect(url_for("profile.profile"))

    return render_template("profile.html")

