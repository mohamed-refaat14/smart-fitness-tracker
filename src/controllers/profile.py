from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from src.repositories.user import users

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
            users.save(current_user)
            flash("Profile updated.", "success")
            return redirect(url_for("profile.profile"))

    return render_template("profile.html")
