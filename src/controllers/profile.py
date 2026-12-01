from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from src import db
from src.models.user import User
profile_bp = Blueprint("profile", __name__)

@profile_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        other = User.query.filter_by(email=email).first()

        if not name or not email:
            flash("Name and email cannot be empty.", "error")
        elif other and other.id != current_user.id:
            flash("This email is used by another account.", "error")
        else:
            current_user.name = name
            current_user.email = email
            db.session.commit()
            flash("Profile updated.", "success")
            return redirect(url_for("profile.profile"))

    return render_template("profile.html")