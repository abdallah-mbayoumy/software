"""Dashboard controller: calorie budget, streaks (FR-16), weekly summary (FR-14), recent activity."""

from datetime import date, timedelta
from flask import Blueprint, render_template, request, session
from models import db, User, Meal, Workout, WeightLog
from routes import login_required

dashboard_bp = Blueprint("dashboard", __name__)


def compute_streaks(user_id: int):
    """FR-16: return (current_streak, personal_best_streak) in consecutive calendar days."""
    dates = sorted({w.date for w in Workout.query.filter_by(user_id=user_id).all()})
    if not dates:
        return 0, 0

    # Personal best: longest run of consecutive days anywhere in history
    best = run = 1
    for prev, cur in zip(dates, dates[1:]):
        run = run + 1 if cur - prev == timedelta(days=1) else 1
        best = max(best, run)

    # Current streak: run ending today or yesterday; a missed day resets it to zero
    today = date.today()
    if dates[-1] < today - timedelta(days=1):
        current = 0
    else:
        current = 1
        for i in range(len(dates) - 1, 0, -1):
            if dates[i] - dates[i - 1] == timedelta(days=1):
                current += 1
            else:
                break
    return current, max(best, current)


def compute_week_summary(user_id: int, week_offset: int, weekly_target: int):
    """FR-14: workouts, adherence and average daily calories for a calendar week.

    week_offset 0 = current week, 1 = last week, 2 = two weeks ago, ...
    """
    today = date.today()
    week_start = today - timedelta(days=today.weekday()) - timedelta(weeks=week_offset)
    week_end = week_start + timedelta(days=6)

    workouts_done = Workout.query.filter(
        Workout.user_id == user_id, Workout.date >= week_start, Workout.date <= week_end
    ).count()

    meals = Meal.query.filter(
        Meal.user_id == user_id, Meal.log_date >= week_start, Meal.log_date <= week_end
    ).all()
    total_calories = sum(m.compute_total_calories() for m in meals)

    # Average over the days that have elapsed in that week (7 for past weeks)
    days_elapsed = min((today - week_start).days + 1, 7)
    avg_daily_calories = int(round(total_calories / days_elapsed)) if days_elapsed > 0 else 0

    adherence = int(round(workouts_done / weekly_target * 100)) if weekly_target > 0 else 0

    return {
        "week_start": week_start,
        "week_end": week_end,
        "workouts_done": workouts_done,
        "weekly_target": weekly_target,
        "adherence": adherence,
        "avg_daily_calories": avg_daily_calories,
        "has_activity": workouts_done > 0 or total_calories > 0,
        "is_current": week_offset == 0,
    }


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

    # FR-14: weekly summary with navigation to past weeks
    week_offset = max(request.args.get("week", 0, type=int), 0)
    week = compute_week_summary(user.id, week_offset, weekly_target)
    weekly_workouts_done = compute_week_summary(user.id, 0, weekly_target)["workouts_done"]

    # FR-16: current streak + personal best
    streak, best_streak = compute_streaks(user.id)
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
        best_streak=best_streak,
        weekly_workouts_done=weekly_workouts_done,
        weekly_target=weekly_target,
        week=week,
        week_offset=week_offset,
        bmi=bmi,
        recent_meals=recent_meals,
        recent_workouts=recent_workouts,
    )


@dashboard_bp.route("/dashboard/progress")
@login_required
def progress():
    """FR-15: Longitudinal progress trend charts (7, 30, or 90 days)."""
    user = db.session.get(User, session["user_id"])
    goal = user.get_active_goal()
    days = request.args.get("days", 30, type=int)
    if days not in (7, 30, 90):
        days = 30

    today = date.today()
    start_date = today - timedelta(days=days - 1)
    labels = [(start_date + timedelta(days=i)).isoformat() for i in range(days)]

    meals = Meal.query.filter(Meal.user_id == user.id, Meal.log_date >= start_date).all()
    cal_by_day = {}
    for m in meals:
        key = m.log_date.isoformat()
        cal_by_day[key] = cal_by_day.get(key, 0) + m.compute_total_calories()
    calories_series = [cal_by_day.get(d, 0) for d in labels]

    workouts = Workout.query.filter(Workout.user_id == user.id, Workout.date >= start_date).all()
    vol_by_day = {}
    for w in workouts:
        key = w.date.isoformat()
        vol_by_day[key] = round(vol_by_day.get(key, 0.0) + w.total_volume(), 1)
    volume_series = [vol_by_day.get(d, 0.0) for d in labels]

    weight_logs = (
        WeightLog.query.filter(WeightLog.user_id == user.id)
        .order_by(WeightLog.recorded_at.asc())
        .all()
    )
    weight_labels = [wl.recorded_at.date().isoformat() for wl in weight_logs if wl.recorded_at.date() >= start_date]
    weight_values = [wl.weight_kg for wl in weight_logs if wl.recorded_at.date() >= start_date]

    has_data = any(calories_series) or any(volume_series) or bool(weight_values)

    return render_template(
        "progress.html",
        days=days,
        labels=labels,
        calories_series=calories_series,
        volume_series=volume_series,
        weight_labels=weight_labels,
        weight_values=weight_values,
        target_calories=goal.target_calories if goal else 2200,
        target_weight=goal.target_weight if goal else None,
        has_data=has_data,
    )
