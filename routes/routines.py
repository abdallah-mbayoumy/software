from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, Exercise, Routine, RoutineExercise
from routes import login_required

routines_bp = Blueprint("routines", __name__, url_prefix="/routines")


@routines_bp.route("/")
@login_required
def index():
    user_id = session["user_id"]
    exercises = (
        Exercise.query.filter_by(is_archived=False)
        .order_by(Exercise.muscle_group.asc(), Exercise.name.asc())
        .all()
    )
    my_routines = (
        Routine.query.filter_by(author_id=user_id)
        .order_by(Routine.created_at.desc())
        .all()
    )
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
    for idx, (ex_raw, sets_raw, reps_raw) in enumerate(
        zip(exercise_ids, sets_list, reps_list), start=1
    ):
        if not ex_raw:
            continue
        try:
            ex_id = int(ex_raw)
            sets = int(sets_raw)
            reps = int(reps_raw)
        except (TypeError, ValueError):
            continue
        if sets > 0 and reps > 0 and db.session.get(Exercise, ex_id):
            valid_items.append((len(valid_items) + 1, ex_id, sets, reps))

    if not valid_items:
        flash("Please add at least one valid exercise with positive sets and reps.", "danger")
        return redirect(url_for("routines.index"))

    routine = Routine(author_id=user_id, name=name, is_public=is_public)
    db.session.add(routine)
    db.session.flush()

    for pos, ex_id, sets, reps in valid_items:
        db.session.add(
            RoutineExercise(
                routine_id=routine.id,
                exercise_id=ex_id,
                position=pos,
                sets=sets,
                reps=reps,
            )
        )

    db.session.commit()
    flash(f"Routine '{routine.name}' created with {len(valid_items)} exercise(s).", "success")
    return redirect(url_for("routines.index"))


@routines_bp.route("/<int:routine_id>/toggle-publish", methods=["POST"])
@login_required
def toggle_publish(routine_id):
    routine = db.session.get(Routine, routine_id)
    if not routine or routine.author_id != session["user_id"]:
        flash("You are not authorized to modify this routine.", "danger")
        return redirect(url_for("routines.index")), 403

    routine.is_public = not routine.is_public
    db.session.commit()
    state = "published to Community Hub" if routine.is_public else "set to Private"
    flash(f"Routine '{routine.name}' {state}.", "success")
    return redirect(url_for("routines.index"))


@routines_bp.route("/<int:routine_id>/delete", methods=["POST"])
@login_required
def delete_routine(routine_id):
    routine = db.session.get(Routine, routine_id)
    if not routine or routine.author_id != session["user_id"]:
        flash("You are not authorized to delete this routine.", "danger")
        return redirect(url_for("routines.index")), 403

    db.session.delete(routine)
    db.session.commit()
    flash("Routine deleted.", "info")
    return redirect(url_for("routines.index"))
