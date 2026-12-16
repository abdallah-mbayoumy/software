"""Workouts controller: session logging, volume calculation, and workout history."""

from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, Exercise, Workout, WorkoutEntry
from routes import login_required

workouts_bp = Blueprint("workouts", __name__, url_prefix="/workouts")


@workouts_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    user_id = session["user_id"]

    if request.method == "POST":
        title = request.form.get("title", "Workout Session").strip() or "Workout Session"
        duration = request.form.get("duration_minutes", type=int) or 45
        notes = request.form.get("notes", "").strip()

        exercise_ids = request.form.getlist("exercise_id")
        sets_list = request.form.getlist("sets")
        reps_list = request.form.getlist("reps")
        weights_list = request.form.getlist("weight_kg")

        entries_to_add = []
        for ex_id, s, r, w in zip(exercise_ids, sets_list, reps_list, weights_list):
            if not ex_id or not s or not r:
                continue
            s_i, r_i = int(s), int(r)
            w_f = float(w) if w else 0.0
            if s_i > 0 and r_i > 0:
                entries_to_add.append((int(ex_id), s_i, r_i, w_f))

        if not entries_to_add:
            flash("Add at least one exercise with positive sets and reps.", "danger")
            return redirect(url_for("workouts.index"))

        workout = Workout(
            user_id=user_id,
            title=title,
            date=date.today(),
            duration_minutes=duration,
            notes=notes,
        )
        db.session.add(workout)
        db.session.flush()

        for ex_id, s_i, r_i, w_f in entries_to_add:
            db.session.add(
                WorkoutEntry(
                    workout_id=workout.id,
                    exercise_id=ex_id,
                    sets=s_i,
                    reps=r_i,
                    weight_kg=w_f,
                )
            )

        db.session.commit()
        flash(f"Logged '{title}' ({workout.total_volume()} kg volume)!", "success")
        return redirect(url_for("workouts.index"))

    # FR-08: exercise catalog search by keyword and/or muscle group
    q = request.args.get("q", "").strip()
    muscle = request.args.get("muscle", "").strip()
    exercise_query = Exercise.query.filter_by(is_archived=False)
    if q:
        exercise_query = exercise_query.filter(Exercise.name.ilike(f"%{q}%"))
    if muscle:
        exercise_query = exercise_query.filter(Exercise.muscle_group == muscle)
    exercises = exercise_query.order_by(Exercise.name.asc()).all()
    searching = bool(q or muscle)
    muscle_groups = [
        row[0]
        for row in db.session.query(Exercise.muscle_group)
        .filter_by(is_archived=False)
        .distinct()
        .order_by(Exercise.muscle_group.asc())
        .all()
    ]

    # FR-07: Workout history filtering (date range, muscle group, exercise) + pagination
    from_date_str = request.args.get("from_date", "").strip()
    to_date_str = request.args.get("to_date", "").strip()
    history_muscle = request.args.get("history_muscle", "").strip()
    history_q = request.args.get("history_q", "").strip()
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = 5

    history_query = Workout.query.filter_by(user_id=user_id)
    if from_date_str:
        try:
            history_query = history_query.filter(Workout.date >= date.fromisoformat(from_date_str))
        except ValueError:
            pass
    if to_date_str:
        try:
            history_query = history_query.filter(Workout.date <= date.fromisoformat(to_date_str))
        except ValueError:
            pass
    if history_muscle or history_q:
        history_query = history_query.join(WorkoutEntry).join(Exercise)
        if history_muscle:
            history_query = history_query.filter(Exercise.muscle_group == history_muscle)
        if history_q:
            history_query = history_query.filter(Exercise.name.ilike(f"%{history_q}%"))
        history_query = history_query.distinct()

    total_history = history_query.count()
    total_pages = max((total_history + per_page - 1) // per_page, 1)
    page = min(page, total_pages)
    history = (
        history_query.order_by(Workout.date.desc(), Workout.id.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return render_template(
        "workouts.html",
        exercises=exercises,
        history=history,
        today=date.today(),
        q=q,
        muscle=muscle,
        muscle_groups=muscle_groups,
        searching=searching,
        from_date=from_date_str,
        to_date=to_date_str,
        history_muscle=history_muscle,
        history_q=history_q,
        page=page,
        total_pages=total_pages,
    )


@workouts_bp.route("/<int:workout_id>/edit", methods=["GET", "POST"])
@login_required
def edit_workout(workout_id):
    """FR-06: Edit a previously logged workout session and its entries."""
    workout = db.session.get(Workout, workout_id)
    if not workout or workout.user_id != session["user_id"]:
        flash("Access denied or workout not found.", "danger")
        return redirect(url_for("workouts.index"))

    if request.method == "POST":
        workout.title = request.form.get("title", workout.title).strip() or workout.title
        duration = request.form.get("duration_minutes", type=int)
        if duration and duration > 0:
            workout.duration_minutes = duration
        workout.notes = request.form.get("notes", "").strip()

        for entry in workout.entries:
            new_sets = request.form.get(f"sets_{entry.id}", type=int)
            new_reps = request.form.get(f"reps_{entry.id}", type=int)
            new_weight = request.form.get(f"weight_{entry.id}", type=float)
            if new_sets and new_sets > 0:
                entry.sets = new_sets
            if new_reps and new_reps > 0:
                entry.reps = new_reps
            if new_weight is not None and new_weight >= 0:
                entry.weight_kg = new_weight

        db.session.commit()
        flash(f"Updated '{workout.title}' ({workout.total_volume()} kg volume).", "success")
        return redirect(url_for("workouts.index"))

    return render_template("workout_edit.html", workout=workout)


@workouts_bp.route("/<int:workout_id>/delete", methods=["POST"])
@login_required
def delete_workout(workout_id):
    workout = db.session.get(Workout, workout_id)
    if workout and workout.user_id == session["user_id"]:
        db.session.delete(workout)
        db.session.commit()
        flash("Workout session deleted.", "info")
    return redirect(url_for("workouts.index"))
