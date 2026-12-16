import re
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User, Goal, WeightLog
from routes import login_required

auth_bp = Blueprint("auth", __name__)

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
        user = User.query.filter_by(email=email).first()

        now = datetime.utcnow()
        if user and user.locked_until and user.locked_until > now:
            remaining_mins = max(1, int((user.locked_until - now).total_seconds() // 60) + 1)
            flash(
                f"Account temporarily locked due to too many failed login attempts. Try again in {remaining_mins} minute(s).",
                "danger",
            )
            return render_template("auth/login.html"), 423

        if user and user.check_password(password):
            user.failed_login_attempts = 0
            user.locked_until = None
            db.session.commit()
            session["user_id"] = user.id
            session["role"] = user.role
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(url_for("dashboard.home"))

        if user:
            user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
            if user.failed_login_attempts >= MAX_FAILED_LOGINS:
                user.locked_until = now + timedelta(minutes=LOCKOUT_MINUTES)
                db.session.commit()
                flash(
                    f"Account locked for {LOCKOUT_MINUTES} minutes after {MAX_FAILED_LOGINS} consecutive failed login attempts.",
                    "danger",
                )
                return render_template("auth/login.html"), 423
            db.session.commit()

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

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "danger")
            return render_template("auth/register.html")

        user = User(name=name, email=email, role="user")
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        # Default goal so dashboard works immediately
        db.session.add(Goal(user_id=user.id, target_calories=2200, weekly_workouts=4))
        db.session.commit()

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
    user = db.session.get(User, session["user_id"])
    goal = user.get_active_goal()

    if request.method == "POST":
        form_type = request.form.get("form_type")

        if form_type == "profile":
            user.name = request.form.get("name", user.name).strip()
            age = request.form.get("age", type=int)
            height = request.form.get("height_cm", type=float)
            weight = request.form.get("weight_kg", type=float)
            gender = request.form.get("gender", "").strip()

            if age and 12 <= age <= 110:
                user.age = age
            if height and 80 <= height <= 260:
                user.height_cm = height
            if weight and 25 <= weight <= 350:
                user.weight_kg = weight
                db.session.add(WeightLog(user_id=user.id, weight_kg=weight))
            if gender:
                user.gender = gender

            db.session.commit()
            flash("Profile updated and BMI recalculated.", "success")

        elif form_type == "goals":
            target_cal = request.form.get("target_calories", type=int)
            target_wt = request.form.get("target_weight", type=float)
            weekly_wo = request.form.get("weekly_workouts", type=int)

            if not target_cal or not (500 <= target_cal <= 10000):
                flash("Daily calorie target must be between 500 and 10,000 kcal.", "danger")
                return redirect(url_for("auth.profile"))

            new_goal = Goal(
                user_id=user.id,
                target_calories=target_cal,
                target_weight=target_wt,
                weekly_workouts=weekly_wo or 4,
                start_date=date.today(),
            )
            db.session.add(new_goal)
            db.session.commit()
            flash("Fitness goals saved!", "success")

        return redirect(url_for("auth.profile"))

    bmi = user.calculate_bmi()
    return render_template("auth/profile.html", user=user, goal=goal, bmi=bmi)
