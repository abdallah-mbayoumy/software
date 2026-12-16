from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, Response
from models import db, User, Goal, Workout, Meal
from routes import login_required
from patterns.strategies import CalorieCalculatorContext, STRATEGY_REGISTRY
from patterns.adapters import get_exporter

tools_bp = Blueprint("tools", __name__, url_prefix="/tools")


@tools_bp.route("/calculator", methods=["GET", "POST"])
@login_required
def calculator():
    """FR-21: Smart TDEE/BMR Calorie Calculator using Strategy Pattern."""
    user = db.session.get(User, session["user_id"])
    result = None
    selected_strategy = "mifflin"
    selected_activity = "moderate"

    if request.method == "POST":
        weight_kg = request.form.get("weight_kg", type=float)
        height_cm = request.form.get("height_cm", type=float)
        age = request.form.get("age", type=int)
        gender = request.form.get("gender", "Male")
        selected_strategy = request.form.get("strategy", "mifflin")
        selected_activity = request.form.get("activity_level", "moderate")
        apply_goal = request.form.get("apply_goal") == "1"

        if not weight_kg or not height_cm or not age or weight_kg <= 0 or height_cm <= 0 or age <= 0:
            flash("Please provide valid positive weight, height, and age.", "danger")
        else:
            strategy_cls = STRATEGY_REGISTRY.get(selected_strategy, STRATEGY_REGISTRY["mifflin"])
            ctx = CalorieCalculatorContext(strategy_cls())
            result = ctx.compute(weight_kg, height_cm, age, gender, selected_activity)

            if apply_goal:
                active = user.get_active_goal()
                new_goal = Goal(
                    user_id=user.id,
                    target_calories=result["tdee"],
                    target_weight=active.target_weight if active else weight_kg,
                    weekly_workouts=active.weekly_workouts if active else 4,
                    start_date=date.today(),
                )
                db.session.add(new_goal)
                db.session.commit()
                flash(
                    f"Applied {result['tdee']} kcal ({result['strategy']}) as your daily calorie goal!",
                    "success",
                )
                return redirect(url_for("tools.calculator"))

    return render_template(
        "tools.html",
        user=user,
        result=result,
        selected_strategy=selected_strategy,
        selected_activity=selected_activity,
    )


@tools_bp.route("/export")
@login_required
def export_data():
    """FR-22: Export user Workouts or Meals as CSV or JSON using Adapter Pattern."""
    user_id = session["user_id"]
    dataset = request.args.get("dataset", "workouts").lower()
    fmt = request.args.get("format", "csv").lower()

    records = []
    if dataset == "meals":
        meals = Meal.query.filter_by(user_id=user_id).order_by(Meal.log_date.desc()).all()
        for m in meals:
            for item in m.items:
                records.append(
                    {
                        "date": m.log_date.isoformat(),
                        "meal_type": m.meal_type,
                        "food": item.food_item.name if item.food_item else "Unknown",
                        "grams": item.quantity_grams,
                        "calories": item.computed_calories,
                    }
                )
    else:
        dataset = "workouts"
        workouts = Workout.query.filter_by(user_id=user_id).order_by(Workout.date.desc()).all()
        for w in workouts:
            records.append(
                {
                    "date": w.date.isoformat(),
                    "title": w.title,
                    "duration_minutes": w.duration_minutes,
                    "total_volume_kg": w.total_volume(),
                    "exercises_count": len(w.entries),
                }
            )

    exporter = get_exporter(fmt)
    payload, mimetype, ext = exporter.export(records)
    filename = f"kinetic_{dataset}.{ext}"
    return Response(
        payload,
        mimetype=mimetype,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
