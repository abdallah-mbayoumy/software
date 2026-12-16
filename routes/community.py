from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, Exercise, Routine, RoutineExercise, Rating, Report
from routes import login_required

community_bp = Blueprint("community", __name__, url_prefix="/community")


@community_bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip().lower()
    muscle = request.args.get("muscle_group", "").strip()

    public_routines = (
        Routine.query.filter_by(is_public=True)
        .order_by(Routine.created_at.desc())
        .all()
    )

    filtered = []
    for r in public_routines:
        ordered = sorted(r.exercises, key=lambda item: item.position)
        r.ordered_exercises = ordered
        scores = [rt.score for rt in r.ratings]
        r.avg_rating = round(sum(scores) / len(scores), 1) if scores else None
        r.rating_count = len(scores)

        if q and q not in r.name.lower() and q not in (r.author.name.lower() if r.author else ""):
            continue
        if muscle and not any(
            item.exercise and item.exercise.muscle_group == muscle for item in ordered
        ):
            continue
        filtered.append(r)

    muscle_groups = [
        row[0]
        for row in db.session.query(Exercise.muscle_group)
        .filter_by(is_archived=False)
        .distinct()
        .order_by(Exercise.muscle_group.asc())
        .all()
    ]

    return render_template(
        "community.html",
        routines=filtered,
        q=request.args.get("q", "").strip(),
        selected_muscle=muscle,
        muscle_groups=muscle_groups,
    )


@community_bp.route("/routine/<int:routine_id>/clone", methods=["POST"])
@login_required
def clone_routine(routine_id):
    user_id = session["user_id"]
    routine = db.session.get(Routine, routine_id)
    if not routine or not routine.is_public:
        flash("Public routine not found.", "danger")
        return redirect(url_for("community.index")), 404

    if routine.author_id == user_id:
        flash("You already own this routine.", "info")
        return redirect(url_for("community.index"))

    cloned = Routine(
        author_id=user_id,
        name=f"{routine.name} (Cloned)",
        is_public=False,
    )
    db.session.add(cloned)
    db.session.flush()

    ordered = sorted(routine.exercises, key=lambda item: item.position)
    for item in ordered:
        db.session.add(
            RoutineExercise(
                routine_id=cloned.id,
                exercise_id=item.exercise_id,
                position=item.position,
                sets=item.sets,
                reps=item.reps,
            )
        )

    db.session.commit()
    flash(f"Cloned '{routine.name}' to your personal routines!", "success")
    return redirect(url_for("routines.index"))


@community_bp.route("/routine/<int:routine_id>/rate", methods=["POST"])
@login_required
def rate_routine(routine_id):
    user_id = session["user_id"]
    routine = db.session.get(Routine, routine_id)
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

    existing = Rating.query.filter_by(user_id=user_id, routine_id=routine_id).first()
    if existing:
        existing.score = score
        existing.comment = comment
        flash("Your rating was updated.", "success")
    else:
        db.session.add(
            Rating(
                user_id=user_id,
                routine_id=routine_id,
                score=score,
                comment=comment,
            )
        )
        flash("Thank you for rating this routine!", "success")

    db.session.commit()
    return redirect(url_for("community.index"))


@community_bp.route("/routine/<int:routine_id>/report", methods=["POST"])
@login_required
def report_routine(routine_id):
    user_id = session["user_id"]
    routine = db.session.get(Routine, routine_id)
    if not routine or not routine.is_public:
        flash("Public routine not found.", "danger")
        return redirect(url_for("community.index")), 404

    reason = request.form.get("reason", "").strip()
    if not reason:
        flash("Please provide a reason for reporting this routine.", "danger")
        return redirect(url_for("community.index"))

    duplicate = Report.query.filter_by(
        reporter_id=user_id,
        target_type="ROUTINE",
        target_id=routine_id,
        status="PENDING",
    ).first()
    if duplicate:
        flash("You have already submitted a pending report for this routine.", "info")
        return redirect(url_for("community.index"))

    db.session.add(
        Report(
            reporter_id=user_id,
            target_type="ROUTINE",
            target_id=routine_id,
            reason=reason[:150],
            status="PENDING",
        )
    )
    db.session.commit()
    flash("Report submitted to the Admin moderation queue.", "success")
    return redirect(url_for("community.index"))
