from datetime import date, timedelta
from flask import Blueprint, render_template, session
from models import db, User, Meal, Workout
from routes import login_required

dashboard_bp = Blueprint("dashboard", __name__)


def compute_workout_streak(user_id: int) -> int:
    dates = sorted({w.date for w in Workout.query.filter_by(user_id=user_id).all()}, reverse=True)
    if not dates:
        return 0
    today = date.today()
    if dates[0] < today - timedelta(days=1):
        return 0
    streak = 1
    for i in range(len(dates) - 1):
        if dates[i] - dates[i + 1] == timedelta(days=1):
            streak += 1
        else:
            break
    return streak


@dashboard_bp.route("/dashboard")
@login_required
def home():
    user = db.session.get(User, session["user_id"])
    goal = user.get_active_goal()
    target_calories = goal.target_calories if goal else 2200
    weekly_target = goal.weekly_workouts if goal else 4

    today = date.today()
    todays_meals = Meal.query.filter_by(user_id=user.id, log_date=today).all()
    calories_eaten = sum(m.compute_total_calories() for m in todays_meals)
    calories_remaining = target_calories - calories_eaten
    pct = min(int((calories_eaten / target_calories) * 100), 100) if target_calories > 0 else 0

    week_start = today - timedelta(days=today.weekday())
    weekly_workouts_done = Workout.query.filter(
        Workout.user_id == user.id, Workout.date >= week_start
    ).count()

    streak = compute_workout_streak(user.id)
    bmi = user.calculate_bmi()

    recent_meals = Meal.query.filter_by(user_id=user.id).order_by(Meal.created_at.desc()).limit(3).all()
    recent_workouts = Workout.query.filter_by(user_id=user.id).order_by(Workout.date.desc(), Workout.id.desc()).limit(3).all()

    return render_template(
        "dashboard.html",
        user=user,
        today=today,
        target_calories=target_calories,
        calories_eaten=calories_eaten,
        calories_remaining=calories_remaining,
        pct=pct,
        streak=streak,
        weekly_workouts_done=weekly_workouts_done,
        weekly_target=weekly_target,
        bmi=bmi,
        recent_meals=recent_meals,
        recent_workouts=recent_workouts,
    )
