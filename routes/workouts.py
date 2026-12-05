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

    history = Workout.query.filter_by(user_id=user_id).order_by(Workout.date.desc(), Workout.id.desc()).all()
    return render_template(
        "workouts.html",
        exercises=exercises,
        history=history,
        today=date.today(),
        q=q,
        muscle=muscle,
        muscle_groups=muscle_groups,
        searching=searching,
    )


@workouts_bp.route("/<int:workout_id>/delete", methods=["POST"])
@login_required
def delete_workout(workout_id):
    workout = db.session.get(Workout, workout_id)
    if workout and workout.user_id == session["user_id"]:
        db.session.delete(workout)
        db.session.commit()
        flash("Workout session deleted.", "info")
    return redirect(url_for("workouts.index"))
