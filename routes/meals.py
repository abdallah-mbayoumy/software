from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User, FoodItem, Meal, MealItem
from routes import login_required

meals_bp = Blueprint("meals", __name__, url_prefix="/meals")


@meals_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    user = db.session.get(User, session["user_id"])
    goal = user.get_active_goal()
    target_calories = goal.target_calories if goal else 2200

    if request.method == "POST":
        meal_type = request.form.get("meal_type", "Lunch")
        food_id = request.form.get("food_item_id", type=int)
        grams = request.form.get("quantity_grams", type=float)

        food = db.session.get(FoodItem, food_id) if food_id else None
        if not food or not grams or grams <= 0:
            flash("Select a valid food item and positive portion in grams.", "danger")
            return redirect(url_for("meals.index"))

        today = date.today()
        meal = Meal.query.filter_by(user_id=user.id, meal_type=meal_type, log_date=today).first()
        if not meal:
            meal = Meal(user_id=user.id, meal_type=meal_type, log_date=today)
            db.session.add(meal)
            db.session.flush()

        computed_cal = int(round((grams / 100.0) * food.calories_per_100g))
        item = MealItem(
            meal_id=meal.id,
            food_item_id=food.id,
            quantity_grams=grams,
            computed_calories=computed_cal,
        )
        db.session.add(item)
        db.session.commit()
        flash(f"Added {food.name} ({computed_cal} kcal) to {meal_type}.", "success")
        return redirect(url_for("meals.index"))

    q = request.args.get("q", "").strip()
    foods_query = FoodItem.query.filter_by(is_archived=False)
    if q:
        foods_query = foods_query.filter(FoodItem.name.ilike(f"%{q}%"))
    foods = foods_query.order_by(FoodItem.name.asc()).all()

    today = date.today()
    todays_meals = Meal.query.filter_by(user_id=user.id, log_date=today).all()
    meal_totals = {t: 0 for t in ["Breakfast", "Lunch", "Dinner", "Snack"]}
    for m in todays_meals:
        meal_totals[m.meal_type] = meal_totals.get(m.meal_type, 0) + m.compute_total_calories()

    total_today = sum(meal_totals.values())
    over_budget = total_today > target_calories
    excess_kcal = total_today - target_calories if over_budget else 0

    return render_template(
        "meals.html",
        foods=foods,
        q=q,
        todays_meals=todays_meals,
        meal_totals=meal_totals,
        total_today=total_today,
        target_calories=target_calories,
        over_budget=over_budget,
        excess_kcal=excess_kcal,
    )


@meals_bp.route("/item/<int:item_id>/edit", methods=["POST"])
@login_required
def edit_item(item_id):
    item = db.session.get(MealItem, item_id)
    if not item or item.meal.user_id != session["user_id"]:
        flash("You are not authorized to edit this meal item.", "danger")
        return redirect(url_for("meals.index")), 403

    grams = request.form.get("quantity_grams", type=float)
    if not grams or grams <= 0:
        flash("Portion must be a positive number of grams.", "danger")
        return redirect(url_for("meals.index"))

    item.quantity_grams = grams
    item.computed_calories = int(round((grams / 100.0) * item.food_item.calories_per_100g))
    db.session.commit()
    flash(
        f"Updated {item.food_item.name} to {int(grams)} g ({item.computed_calories} kcal).",
        "success",
    )
    return redirect(url_for("meals.index"))


@meals_bp.route("/item/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    item = db.session.get(MealItem, item_id)
    if not item or item.meal.user_id != session["user_id"]:
        flash("You are not authorized to delete this meal item.", "danger")
        return redirect(url_for("meals.index")), 403

    db.session.delete(item)
    db.session.commit()
    flash("Food item removed.", "info")
    return redirect(url_for("meals.index"))
