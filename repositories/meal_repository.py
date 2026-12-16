from datetime import date
from models import db, FoodItem, Meal, MealItem
from repositories.base import BaseRepository


class MealRepository(BaseRepository):
    def __init__(self):
        super().__init__(Meal)

    def list_active_foods(self, query_text: str = ""):
        q = FoodItem.query.filter_by(is_archived=False)
        if query_text:
            q = q.filter(FoodItem.name.ilike(f"%{query_text}%"))
        return q.order_by(FoodItem.name.asc()).all()

    def get_food(self, food_id: int):
        return db.session.get(FoodItem, food_id)

    def add_food_to_meal(self, user_id: int, meal_type: str, food: FoodItem, grams: float, log_date=None) -> MealItem:
        target_date = log_date or date.today()
        meal = Meal.query.filter_by(user_id=user_id, meal_type=meal_type, log_date=target_date).first()
        if not meal:
            meal = Meal(user_id=user_id, meal_type=meal_type, log_date=target_date)
            self.add(meal)
            self.flush()
        computed_cal = int(round((grams / 100.0) * food.calories_per_100g))
        item = MealItem(
            meal_id=meal.id,
            food_item_id=food.id,
            quantity_grams=grams,
            computed_calories=computed_cal,
        )
        db.session.add(item)
        self.commit()
        return item

    def get_item_for_user(self, item_id: int, user_id: int):
        item = db.session.get(MealItem, item_id)
        if item and item.meal.user_id == user_id:
            return item
        return None

    def update_item_portion(self, item: MealItem, grams: float) -> MealItem:
        item.quantity_grams = grams
        item.computed_calories = int(round((grams / 100.0) * item.food_item.calories_per_100g))
        self.commit()
        return item

    def delete_item(self, item: MealItem) -> None:
        db.session.delete(item)
        self.commit()

    def get_meals_for_date(self, user_id: int, target_date=None):
        return Meal.query.filter_by(user_id=user_id, log_date=target_date or date.today()).all()
