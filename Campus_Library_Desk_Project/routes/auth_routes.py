from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from services.auth_service import authenticate_user

bp = Blueprint("auth_routes", __name__)

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("Enter both your username and password.", "danger")
            return render_template("login.html")
        user, result = authenticate_user(username, password)
        if result == "locked":
            flash("This account is locked after 3 failed attempts. Ask a librarian to unlock it.", "danger")
        elif result != "success":
            flash("The username or password is incorrect.", "danger")
        else:
            session.clear()
            session.permanent = True
            session["user_id"] = user.id
            flash(f"Welcome back, {user.full_name}.", "success")
            endpoint = "librarian_routes.dashboard" if user.role == "librarian" else "student_routes.dashboard"
            return redirect(url_for(endpoint))
    return render_template("login.html")

@bp.post("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("auth_routes.login"))
