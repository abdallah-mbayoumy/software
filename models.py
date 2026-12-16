from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    age = db.Column(db.Integer, nullable=True)
    height_cm = db.Column(db.Float, nullable=True)
    weight_kg = db.Column(db.Float, nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    role = db.Column(db.String(20), nullable=False, default="user")
    failed_login_attempts = db.Column(db.Integer, nullable=False, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)

    goals = db.relationship("Goal", backref="user", cascade="all, delete-orphan", lazy=True)
    weight_logs = db.relationship("WeightLog", backref="user", cascade="all, delete-orphan", lazy=True)
    meals = db.relationship("Meal", backref="user", cascade="all, delete-orphan", lazy=True)
    workouts = db.relationship("Workout", backref="user", cascade="all, delete-orphan", lazy=True)
    routines = db.relationship("Routine", backref="author", cascade="all, delete-orphan", lazy=True)
    ratings = db.relationship("Rating", backref="user", cascade="all, delete-orphan", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def calculate_bmi(self):
        if not self.height_cm or not self.weight_kg or self.height_cm <= 0:
            return None
        height_m = self.height_cm / 100.0
        return round(self.weight_kg / (height_m * height_m), 1)

    def get_active_goal(self):
        return Goal.query.filter_by(user_id=self.id).order_by(Goal.id.desc()).first()

    def is_admin(self) -> bool:
        return self.role == "admin"


class Goal(db.Model):
    __tablename__ = "goals"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    target_calories = db.Column(db.Integer, nullable=False, default=2200)
    target_weight = db.Column(db.Float, nullable=True)
    weekly_workouts = db.Column(db.Integer, nullable=False, default=4)
    start_date = db.Column(db.Date, nullable=False, default=date.today)


class WeightLog(db.Model):
    __tablename__ = "weight_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    recorded_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class FoodItem(db.Model):
    __tablename__ = "food_items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    calories_per_100g = db.Column(db.Integer, nullable=False)
    protein_per_100g = db.Column(db.Float, nullable=False, default=0.0)
    carbs_per_100g = db.Column(db.Float, nullable=False, default=0.0)
    fat_per_100g = db.Column(db.Float, nullable=False, default=0.0)
    serving_size = db.Column(db.String(50), nullable=True, default="100 g")
    is_archived = db.Column(db.Boolean, nullable=False, default=False)


class Meal(db.Model):
    __tablename__ = "meals"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    meal_type = db.Column(db.String(30), nullable=False)  # Breakfast, Lunch, Dinner, Snack
    log_date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    items = db.relationship("MealItem", backref="meal", cascade="all, delete-orphan", lazy=True)

    def compute_total_calories(self) -> int:
        return sum(item.computed_calories for item in self.items)


class MealItem(db.Model):
    __tablename__ = "meal_items"

    id = db.Column(db.Integer, primary_key=True)
    meal_id = db.Column(db.Integer, db.ForeignKey("meals.id", ondelete="CASCADE"), nullable=False)
    food_item_id = db.Column(db.Integer, db.ForeignKey("food_items.id", ondelete="RESTRICT"), nullable=False)
    quantity_grams = db.Column(db.Float, nullable=False)
    computed_calories = db.Column(db.Integer, nullable=False)

    food_item = db.relationship("FoodItem", lazy=True)


class Exercise(db.Model):
    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    muscle_group = db.Column(db.String(50), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    is_archived = db.Column(db.Boolean, nullable=False, default=False)


class Workout(db.Model):
    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(100), nullable=False, default="Workout Session")
    date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    duration_minutes = db.Column(db.Integer, nullable=False, default=45)
    notes = db.Column(db.Text, nullable=True)

    entries = db.relationship("WorkoutEntry", backref="workout", cascade="all, delete-orphan", lazy=True)

    def total_volume(self) -> float:
        return round(sum(e.sets * e.reps * e.weight_kg for e in self.entries), 1)


class WorkoutEntry(db.Model):
    __tablename__ = "workout_entries"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id", ondelete="CASCADE"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id", ondelete="RESTRICT"), nullable=False)
    sets = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    weight_kg = db.Column(db.Float, nullable=False, default=0.0)

    exercise = db.relationship("Exercise", lazy=True)


# --- Phase 5 Models (included in schema for seamless Phase 5 expansion) ---

class Routine(db.Model):
    __tablename__ = "routines"

    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    is_public = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    exercises = db.relationship("RoutineExercise", backref="routine", cascade="all, delete-orphan", lazy=True)
    ratings = db.relationship("Rating", backref="routine", cascade="all, delete-orphan", lazy=True)


class RoutineExercise(db.Model):
    __tablename__ = "routine_exercises"

    id = db.Column(db.Integer, primary_key=True)
    routine_id = db.Column(db.Integer, db.ForeignKey("routines.id", ondelete="CASCADE"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id", ondelete="RESTRICT"), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=1)
    sets = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)

    exercise = db.relationship("Exercise", lazy=True)


class Rating(db.Model):
    __tablename__ = "ratings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    routine_id = db.Column(db.Integer, db.ForeignKey("routines.id", ondelete="CASCADE"), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    target_type = db.Column(db.String(30), nullable=False)
    target_id = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="PENDING")
    submitted_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    target_entity = db.Column(db.String(50), nullable=False)
    target_id = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


# --- Bonus v2 Models (FR-23 Hydration & FR-25 Body Measurements) ---

class WaterLog(db.Model):
    __tablename__ = "water_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    amount_ml = db.Column(db.Integer, nullable=False)
    log_date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    recorded_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class BodyMeasurement(db.Model):
    __tablename__ = "body_measurements"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    waist_cm = db.Column(db.Float, nullable=True)
    chest_cm = db.Column(db.Float, nullable=True)
    arms_cm = db.Column(db.Float, nullable=True)
    hips_cm = db.Column(db.Float, nullable=True)
    recorded_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
