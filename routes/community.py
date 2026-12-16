from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from routes import login_required
from repositories import RoutineRepository, WorkoutRepository

community_bp = Blueprint("community", __name__, url_prefix="/community")
routine_repo = RoutineRepository()
workout_repo = WorkoutRepository()


@community_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip().lower()
    muscle = request.args.get("muscle_group", "").strip()

    filtered = []
    for r in routine_repo.list_public():
        ordered = sorted(r.exercises, key=lambda item: item.position)
        r.ordered_exercises = ordered
        scores = [rt.score for rt in r.ratings]
        r.avg_rating = round(sum(scores) / len(scores), 1) if scores else None
        r.rating_count = len(scores)

        if q and q not in r.name.lower() and q not in (r.author.name.lower() if r.author else ""):
            continue
        if muscle and not any(item.exercise and item.exercise.muscle_group == muscle for item in ordered):
            continue
        filtered.append(r)

    return render_template(
        "community.html",
        routines=filtered,
        q=request.args.get("q", "").strip(),
        selected_muscle=muscle,
        muscle_groups=workout_repo.list_muscle_groups(),
    )


@community_bp.route("/routine/<int:routine_id>/clone", methods=["POST"])
@login_required
def clone_routine(routine_id):
    user_id = session["user_id"]
    routine = routine_repo.get_by_id(routine_id)
    if not routine or not routine.is_public:
        flash("Public routine not found.", "danger")
        return redirect(url_for("community.index")), 404

    if routine.author_id == user_id:
        flash("You already own this routine.", "info")
        return redirect(url_for("community.index"))

    routine_repo.clone_to_user(routine, user_id)
    flash(f"Cloned '{routine.name}' to your personal routines!", "success")
    return redirect(url_for("routines.index"))


@community_bp.route("/routine/<int:routine_id>/rate", methods=["POST"])
@login_required
def rate_routine(routine_id):
    user_id = session["user_id"]
    routine = routine_repo.get_by_id(routine_id)
    if not routine or not routine.is_public:
        flash("Public routine not found.", "danger")
        return redirect(url_for("community.index")), 404

    if routine.author_id == user_id:
        flash("You cannot rate your own routine.", "danger")
        return redirect(url_for("community.index")), 403

    score = request.form.get("score", type=int)
    comment = request.form.get("comment", "").strip()
    if not score or not (1 <= score <= 5):
        flash("Rating score must be between 1 and 5 stars.", "danger")
        return redirect(url_for("community.index"))

    updated = routine_repo.upsert_rating(user_id, routine_id, score, comment)
    flash("Your rating was updated." if updated else "Thank you for rating this routine!", "success")
    return redirect(url_for("community.index"))


@community_bp.route("/routine/<int:routine_id>/report", methods=["POST"])
@login_required
def report_routine(routine_id):
    user_id = session["user_id"]
    routine = routine_repo.get_by_id(routine_id)
    if not routine or not routine.is_public:
        flash("Public routine not found.", "danger")
        return redirect(url_for("community.index")), 404

    reason = request.form.get("reason", "").strip()
    if not reason:
        flash("Please provide a reason for reporting this routine.", "danger")
        return redirect(url_for("community.index"))

    created = routine_repo.create_report_if_not_pending(user_id, routine_id, reason)
    if not created:
        flash("You have already submitted a pending report for this routine.", "info")
    else:
        flash("Report submitted to the Admin moderation queue.", "success")
    return redirect(url_for("community.index"))
