import re
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from routes import login_required
from repositories import UserRepository

auth_bp = Blueprint("auth", __name__)
user_repo = UserRepository()

MAX_FAILED_LOGINS = 5
LOCKOUT_MINUTES = 15


def is_strong_password(password: str) -> bool:
    """FR-01: At least 8 characters with uppercase, lowercase, and a digit."""
    if not password or len(password) < 8:
        return False
    return bool(
        re.search(r"[A-Z]", password)
        and re.search(r"[a-z]", password)
        and re.search(r"\d", password)
    )


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = user_repo.get_by_email(email)

        now = datetime.utcnow()
        if user and user.locked_until and user.locked_until > now:
            remaining_mins = max(1, int((user.locked_until - now).total_seconds() // 60) + 1)
            flash(
                f"Account temporarily locked due to too many failed login attempts. Try again in {remaining_mins} minute(s).",
                "danger",
            )
            return render_template("auth/login.html"), 423

        if user and user.check_password(password):
            user_repo.reset_login_failures(user)
            session["user_id"] = user.id
            session["role"] = user.role
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(url_for("dashboard.home"))

        if user and user_repo.record_failed_login(user, MAX_FAILED_LOGINS, LOCKOUT_MINUTES):
            flash(
                f"Account locked for {LOCKOUT_MINUTES} minutes after {MAX_FAILED_LOGINS} consecutive failed login attempts.",
                "danger",
            )
            return render_template("auth/login.html"), 423

        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not is_strong_password(password):
            flash(
                "Please provide a valid name, email, and strong password (min 8 chars, uppercase, lowercase, and a number).",
                "danger",
            )
            return render_template("auth/register.html")

        if user_repo.get_by_email(email):
            flash("An account with that email already exists.", "danger")
            return render_template("auth/register.html")

        user_repo.create_user_with_default_goal(name=name, email=email, password=password)
        flash("Account created! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = user_repo.get_by_id(session["user_id"])
    goal = user.get_active_goal()

    if request.method == "POST":
        form_type = request.form.get("form_type")

        if form_type == "profile":
            user_repo.update_profile(
                user=user,
                name=request.form.get("name", user.name).strip(),
                age=request.form.get("age", type=int),
                height=request.form.get("height_cm", type=float),
                weight=request.form.get("weight_kg", type=float),
                gender=request.form.get("gender", "").strip(),
            )
            flash("Profile updated and BMI recalculated.", "success")

        elif form_type == "goals":
            target_cal = request.form.get("target_calories", type=int)
            target_wt = request.form.get("target_weight", type=float)
            weekly_wo = request.form.get("weekly_workouts", type=int)

            if not target_cal or not (500 <= target_cal <= 10000):
                flash("Daily calorie target must be between 500 and 10,000 kcal.", "danger")
                return redirect(url_for("auth.profile"))

            user_repo.add_goal(user.id, target_cal, target_wt, weekly_wo)
            flash("Fitness goals saved!", "success")

        return redirect(url_for("auth.profile"))

    bmi = user.calculate_bmi()
    return render_template("auth/profile.html", user=user, goal=goal, bmi=bmi)
