"""Routines controller (FR-17): custom ordered workout templates, public/private toggle, and ownership-checked deletion."""
"""Routines controller (FR-17): custom ordered workout templates, public/private toggle, and ownership-checked deletion."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, Exercise
from routes import login_required
from repositories import RoutineRepository, WorkoutRepository

routines_bp = Blueprint("routines", __name__, url_prefix="/routines")
routine_repo = RoutineRepository()
workout_repo = WorkoutRepository()


@routines_bp.route("/")
@login_required
def index():
    user_id = session["user_id"]
    exercises = workout_repo.list_active_exercises()
    my_routines = routine_repo.list_by_author(user_id)
    for r in my_routines:
        r.ordered_exercises = sorted(r.exercises, key=lambda re_item: re_item.position)
    return render_template("routines.html", exercises=exercises, routines=my_routines)


@routines_bp.route("/create", methods=["POST"])
@login_required
def create_routine():
    user_id = session["user_id"]
    name = request.form.get("name", "").strip()
    is_public = request.form.get("is_public") == "on"

    exercise_ids = request.form.getlist("exercise_id")
    sets_list = request.form.getlist("sets")
    reps_list = request.form.getlist("reps")

    if not name:
        flash("Routine name is required.", "danger")
        return redirect(url_for("routines.index"))

    valid_items = []
    for ex_raw, sets_raw, reps_raw in zip(exercise_ids, sets_list, reps_list):
        if not ex_raw:
            continue
        try:
            ex_id, sets, reps = int(ex_raw), int(sets_raw), int(reps_raw)
        except (TypeError, ValueError):
            continue
        if sets > 0 and reps > 0 and db.session.get(Exercise, ex_id):
            valid_items.append((len(valid_items) + 1, ex_id, sets, reps))

    if not valid_items:
        flash("Please add at least one valid exercise with positive sets and reps.", "danger")
        return redirect(url_for("routines.index"))

    routine = routine_repo.create_with_exercises(user_id, name, is_public, valid_items)
    flash(f"Routine '{routine.name}' created with {len(valid_items)} exercise(s).", "success")
    return redirect(url_for("routines.index"))


@routines_bp.route("/<int:routine_id>/toggle-publish", methods=["POST"])
@login_required
def toggle_publish(routine_id):
    routine = routine_repo.get_by_id(routine_id)
    if not routine or routine.author_id != session["user_id"]:
        flash("You are not authorized to modify this routine.", "danger")
        return redirect(url_for("routines.index")), 403

    is_pub = routine_repo.toggle_publish(routine)
    state = "published to Community Hub" if is_pub else "set to Private"
    flash(f"Routine '{routine.name}' {state}.", "success")
    return redirect(url_for("routines.index"))


@routines_bp.route("/<int:routine_id>/delete", methods=["POST"])
@login_required
def delete_routine(routine_id):
    routine = routine_repo.get_by_id(routine_id)
    if not routine or routine.author_id != session["user_id"]:
        flash("You are not authorized to delete this routine.", "danger")
        return redirect(url_for("routines.index")), 403

    routine_repo.delete(routine)
    routine_repo.commit()
    flash("Routine deleted.", "info")
    return redirect(url_for("routines.index"))
