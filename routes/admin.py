"""Admin controller: moderation queue, audit logging, and food/exercise catalog CRUD (FR-20)."""

from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User, FoodItem, Exercise, Routine, Rating, Report, AuditLog
from routes import login_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        user = db.session.get(User, session["user_id"])
        if not user or not user.is_admin():
            flash("Administrator access required.", "danger")
            return redirect(url_for("dashboard.home"))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route("/")
@admin_required
def index():
    tab = request.args.get("tab", "reports")
    reports = Report.query.order_by(Report.submitted_at.desc()).all()
    foods = FoodItem.query.order_by(FoodItem.name.asc()).all()
    exercises = Exercise.query.order_by(Exercise.name.asc()).all()
    audit_logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(25).all()
    pending_count = sum(1 for r in reports if r.status == "PENDING")

    return render_template(
        "admin.html",
        tab=tab,
        reports=reports,
        foods=foods,
        exercises=exercises,
        audit_logs=audit_logs,
        pending_count=pending_count,
    )


@admin_bp.route("/report/<int:report_id>/resolve", methods=["POST"])
@admin_required
def resolve_report(report_id):
    report = db.session.get(Report, report_id)
    if not report:
        flash("Report not found.", "warning")
        return redirect(url_for("admin.index", tab="reports"))

    action = request.form.get("action", "DISMISS").upper()
    admin_id = session["user_id"]

    if action == "HIDE":
        if report.target_type == "Routine":
            routine = db.session.get(Routine, report.target_id)
            if routine:
                routine.is_public = False
        report.status = "RESOLVED"
        log_action = "HIDE_CONTENT"
    elif action == "DELETE":
        if report.target_type == "Routine":
            routine = db.session.get(Routine, report.target_id)
            if routine:
                db.session.delete(routine)
        elif report.target_type == "Rating":
            rating = db.session.get(Rating, report.target_id)
            if rating:
                db.session.delete(rating)
        report.status = "RESOLVED"
        log_action = "DELETE_CONTENT"
    else:
        report.status = "DISMISSED"
        log_action = "DISMISS_REPORT"

    db.session.add(
        AuditLog(
            admin_id=admin_id,
            action=log_action,
            target_entity=report.target_type,
            target_id=report.target_id,
        )
    )
    db.session.commit()
    flash(f"Report #{report.id} updated ({log_action}).", "success")
    return redirect(url_for("admin.index", tab="reports"))


@admin_bp.route("/foods/add", methods=["POST"])
@admin_required
def add_food():
    name = request.form.get("name", "").strip()
    calories = request.form.get("calories_per_100g", type=int)
    protein = request.form.get("protein_per_100g", type=float) or 0.0
    serving = request.form.get("serving_size", "100 g").strip() or "100 g"

    if not name or calories is None or calories < 0:
        flash("Provide a valid food name and non-negative calories.", "danger")
        return redirect(url_for("admin.index", tab="foods"))

    if FoodItem.query.filter(db.func.lower(FoodItem.name) == name.lower()).first():
        flash("Food item name must be unique.", "danger")
        return redirect(url_for("admin.index", tab="foods"))

    food = FoodItem(
        name=name,
        calories_per_100g=calories,
        protein_per_100g=protein,
        serving_size=serving,
    )
    db.session.add(food)
    db.session.flush()
    db.session.add(
        AuditLog(admin_id=session["user_id"], action="ADD_FOOD", target_entity="FoodItem", target_id=food.id)
    )
    db.session.commit()
    flash(f"Added food item '{food.name}'.", "success")
    return redirect(url_for("admin.index", tab="foods"))


@admin_bp.route("/foods/<int:food_id>/archive", methods=["POST"])
@admin_required
def toggle_archive_food(food_id):
    food = db.session.get(FoodItem, food_id)
    if food:
        food.is_archived = not food.is_archived
        action = "ARCHIVE_FOOD" if food.is_archived else "RESTORE_FOOD"
        db.session.add(
            AuditLog(admin_id=session["user_id"], action=action, target_entity="FoodItem", target_id=food.id)
        )
        db.session.commit()
        flash(f"Food '{food.name}' {'archived' if food.is_archived else 'restored'}.", "info")
    return redirect(url_for("admin.index", tab="foods"))


@admin_bp.route("/exercises/add", methods=["POST"])
@admin_required
def add_exercise():
    name = request.form.get("name", "").strip()
    muscle_group = request.form.get("muscle_group", "").strip()
    description = request.form.get("description", "").strip()

    if not name or not muscle_group:
        flash("Provide both exercise name and muscle group.", "danger")
        return redirect(url_for("admin.index", tab="exercises"))

    if Exercise.query.filter(db.func.lower(Exercise.name) == name.lower()).first():
        flash("Exercise name must be unique.", "danger")
        return redirect(url_for("admin.index", tab="exercises"))

    ex = Exercise(name=name, muscle_group=muscle_group, description=description)
    db.session.add(ex)
    db.session.flush()
    db.session.add(
        AuditLog(admin_id=session["user_id"], action="ADD_EXERCISE", target_entity="Exercise", target_id=ex.id)
    )
    db.session.commit()
    flash(f"Added exercise '{ex.name}'.", "success")
    return redirect(url_for("admin.index", tab="exercises"))


@admin_bp.route("/exercises/<int:ex_id>/archive", methods=["POST"])
@admin_required
def toggle_archive_exercise(ex_id):
    ex = db.session.get(Exercise, ex_id)
    if ex:
        ex.is_archived = not ex.is_archived
        action = "ARCHIVE_EXERCISE" if ex.is_archived else "RESTORE_EXERCISE"
        db.session.add(
            AuditLog(admin_id=session["user_id"], action=action, target_entity="Exercise", target_id=ex.id)
        )
        db.session.commit()
        flash(f"Exercise '{ex.name}' {'archived' if ex.is_archived else 'restored'}.", "info")
    return redirect(url_for("admin.index", tab="exercises"))
