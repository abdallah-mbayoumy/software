from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from routes import login_required
from repositories import UserRepository, MealRepository

meals_bp = Blueprint("meals", __name__, url_prefix="/meals")
user_repo = UserRepository()
meal_repo = MealRepository()


@meals_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    user = user_repo.get_by_id(session["user_id"])
    goal = user.get_active_goal()
    target_calories = goal.target_calories if goal else 2200

    if request.method == "POST":
        meal_type = request.form.get("meal_type", "Lunch")
        food_id = request.form.get("food_item_id", type=int)
        grams = request.form.get("quantity_grams", type=float)

        food = meal_repo.get_food(food_id) if food_id else None
        if not food or not grams or grams <= 0:
            flash("Select a valid food item and positive portion in grams.", "danger")
            return redirect(url_for("meals.index"))

        item = meal_repo.add_food_to_meal(user.id, meal_type, food, grams)
        flash(f"Added {food.name} ({item.computed_calories} kcal) to {meal_type}.", "success")
        return redirect(url_for("meals.index"))

    q = request.args.get("q", "").strip()
    foods = meal_repo.list_active_foods(q)
    todays_meals = meal_repo.get_meals_for_date(user.id)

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
    item = meal_repo.get_item_for_user(item_id, session["user_id"])
    if not item:
        flash("You are not authorized to edit this meal item.", "danger")
        return redirect(url_for("meals.index")), 403

    grams = request.form.get("quantity_grams", type=float)
    if not grams or grams <= 0:
        flash("Portion must be a positive number of grams.", "danger")
        return redirect(url_for("meals.index"))

    meal_repo.update_item_portion(item, grams)
    flash(
        f"Updated {item.food_item.name} to {int(grams)} g ({item.computed_calories} kcal).",
        "success",
    )
    return redirect(url_for("meals.index"))


@meals_bp.route("/item/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    item = meal_repo.get_item_for_user(item_id, session["user_id"])
    if not item:
        flash("You are not authorized to delete this meal item.", "danger")
        return redirect(url_for("meals.index")), 403

    meal_repo.delete_item(item)
    flash("Food item removed.", "info")
    return redirect(url_for("meals.index"))
