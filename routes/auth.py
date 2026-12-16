from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User, Goal, WeightLog
from routes import login_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session["user_id"] = user.id
            session["role"] = user.role
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(url_for("dashboard.home"))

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

        if not name or not email or len(password) < 6:
            flash("Please provide a valid name, email, and password (min 6 chars).", "danger")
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
<<<<<<< HEAD
=======

# Auth & Profile controller (FR-01 to FR-04)
>>>>>>> master
