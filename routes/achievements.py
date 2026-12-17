"""Achievements controller (FR-24): computes per-exercise Personal Records (PRs) and unlocks milestone badges via repositories."""
"""Achievements controller (FR-24): computes per-exercise Personal Records (PRs) and unlocks milestone badges via repositories."""
from flask import Blueprint, render_template, session
from routes import login_required
from repositories import WorkoutRepository, RoutineRepository, WellnessRepository

achievements_bp = Blueprint("achievements", __name__, url_prefix="/achievements")
workout_repo = WorkoutRepository()
routine_repo = RoutineRepository()
wellness_repo = WellnessRepository()


@achievements_bp.route("/")
@login_required
def index():
    """FR-24: Personal Records (PRs) and Achievement Badges Board."""
    user_id = session["user_id"]
    workouts = workout_repo.list_for_user(user_id)
    routines = routine_repo.list_by_author(user_id)
    water_today = sum(w.amount_ml for w in wellness_repo.get_water_logs_for_date(user_id))
    measurements = wellness_repo.list_measurements(user_id)

    # Compute Personal Records (max weight & best entry volume per exercise)
    pr_map = {}
    max_weight_overall = 0.0
    for w in workouts:
        for e in w.entries:
            ex_name = e.exercise.name if e.exercise else f"Exercise #{e.exercise_id}"
            muscle = e.exercise.muscle_group if e.exercise else "General"
            vol = round(e.sets * e.reps * e.weight_kg, 1)
            if e.weight_kg > max_weight_overall:
                max_weight_overall = e.weight_kg

            current = pr_map.get(ex_name)
            if not current or e.weight_kg > current["max_weight"] or (
                e.weight_kg == current["max_weight"] and vol > current["best_volume"]
            ):
                pr_map[ex_name] = {
                    "exercise": ex_name,
                    "muscle_group": muscle,
                    "max_weight": e.weight_kg,
                    "best_volume": vol,
                    "sets_reps": f"{e.sets}×{e.reps}",
                    "achieved_on": w.date.isoformat(),
                }

    personal_records = sorted(pr_map.values(), key=lambda x: x["max_weight"], reverse=True)

    has_public_routine = any(r.is_public for r in routines)
    badges = [
        {
            "title": "First Workout",
            "desc": "Log your first workout session.",
            "unlocked": len(workouts) >= 1,
        },
        {
            "title": "5-Session Warrior",
            "desc": "Complete at least 5 workout sessions.",
            "unlocked": len(workouts) >= 5,
        },
        {
            "title": "Heavy Lifter",
            "desc": "Lift 80 kg or more on any exercise.",
            "unlocked": max_weight_overall >= 80.0,
        },
        {
            "title": "Hydration Hero",
            "desc": "Log at least 2,000 mL of water in a single day.",
            "unlocked": water_today >= 2000,
        },
        {
            "title": "Community Contributor",
            "desc": "Publish a custom routine to the Community Hub.",
            "unlocked": has_public_routine,
        },
        {
            "title": "Body Tracker",
            "desc": "Record your first body measurement entry.",
            "unlocked": len(measurements) >= 1,
        },
    ]
    unlocked_count = sum(1 for b in badges if b["unlocked"])

    return render_template(
        "achievements.html",
        personal_records=personal_records,
        badges=badges,
        unlocked_count=unlocked_count,
        total_badges=len(badges),
    )
