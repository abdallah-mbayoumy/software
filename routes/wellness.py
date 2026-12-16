from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from routes import login_required
from repositories import WellnessRepository

wellness_bp = Blueprint("wellness", __name__, url_prefix="/wellness")
wellness_repo = WellnessRepository()

DAILY_WATER_GOAL_ML = 2500


@wellness_bp.route("/")
@login_required
def index():
    user_id = session["user_id"]
    water_logs = wellness_repo.get_water_logs_for_date(user_id)
    total_water_ml = sum(w.amount_ml for w in water_logs)
    water_pct = min(100, int(round((total_water_ml / DAILY_WATER_GOAL_ML) * 100)))
    measurements = wellness_repo.list_measurements(user_id)

    return render_template(
        "wellness.html",
        water_logs=water_logs,
        total_water_ml=total_water_ml,
        water_goal_ml=DAILY_WATER_GOAL_ML,
        water_pct=water_pct,
        measurements=measurements,
    )


@wellness_bp.route("/water", methods=["POST"])
@login_required
def add_water():
    amount = request.form.get("amount_ml", type=int)
    if not amount or not (1 <= amount <= 5000):
        flash("Water amount must be between 1 and 5,000 mL.", "danger")
        return redirect(url_for("wellness.index"))

    wellness_repo.log_water(session["user_id"], amount)
    flash(f"Logged {amount} mL of water.", "success")
    return redirect(url_for("wellness.index"))


@wellness_bp.route("/water/<int:log_id>/delete", methods=["POST"])
@login_required
def delete_water(log_id):
    log = wellness_repo.get_water_log_for_user(log_id, session["user_id"])
    if not log:
        flash("You are not authorized to delete this water log.", "danger")
        return redirect(url_for("wellness.index")), 403

    wellness_repo.delete_water_log(log)
    flash("Water entry deleted.", "info")
    return redirect(url_for("wellness.index"))


@wellness_bp.route("/measurements", methods=["POST"])
@login_required
def add_measurement():
    waist = request.form.get("waist_cm", type=float)
    chest = request.form.get("chest_cm", type=float)
    arms = request.form.get("arms_cm", type=float)
    hips = request.form.get("hips_cm", type=float)

    values = [v for v in (waist, chest, arms, hips) if v is not None]
    if not values or any(not (15 <= v <= 250) for v in values):
        flash("Provide at least one valid body measurement (15-250 cm).", "danger")
        return redirect(url_for("wellness.index"))

    wellness_repo.log_measurement(session["user_id"], waist, chest, arms, hips)
    flash("Body measurements recorded!", "success")
    return redirect(url_for("wellness.index"))


@wellness_bp.route("/measurements/<int:meas_id>/delete", methods=["POST"])
@login_required
def delete_measurement(meas_id):
    m = wellness_repo.get_measurement_for_user(meas_id, session["user_id"])
    if not m:
        flash("You are not authorized to delete this measurement.", "danger")
        return redirect(url_for("wellness.index")), 403

    wellness_repo.delete_measurement(m)
    flash("Measurement deleted.", "info")
    return redirect(url_for("wellness.index"))
