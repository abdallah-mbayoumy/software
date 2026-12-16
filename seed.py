from datetime import date, timedelta
from models import db, User, Goal, WeightLog, FoodItem, Exercise, Meal, MealItem, Workout, WorkoutEntry


def seed_database():
    """Seeds sample food items, exercises, and a demo user if database is empty."""
    if FoodItem.query.first() is None:
        foods = [
            FoodItem(name="Grilled Chicken Breast", calories_per_100g=165, protein_per_100g=31.0, carbs_per_100g=0.0, fat_per_100g=3.6, serving_size="100 g"),
            FoodItem(name="Brown Rice (Cooked)", calories_per_100g=112, protein_per_100g=2.6, carbs_per_100g=23.5, fat_per_100g=0.9, serving_size="100 g"),
            FoodItem(name="Chicken Thigh (Roasted)", calories_per_100g=209, protein_per_100g=26.0, carbs_per_100g=0.0, fat_per_100g=10.9, serving_size="100 g"),
            FoodItem(name="Whole Egg (Boiled)", calories_per_100g=155, protein_per_100g=13.0, carbs_per_100g=1.1, fat_per_100g=11.0, serving_size="100 g"),
            FoodItem(name="Oatmeal (Dry)", calories_per_100g=389, protein_per_100g=16.9, carbs_per_100g=66.3, fat_per_100g=6.9, serving_size="100 g"),
            FoodItem(name="Banana", calories_per_100g=89, protein_per_100g=1.1, carbs_per_100g=22.8, fat_per_100g=0.3, serving_size="100 g"),
            FoodItem(name="Greek Yogurt (Plain)", calories_per_100g=59, protein_per_100g=10.0, carbs_per_100g=3.6, fat_per_100g=0.4, serving_size="100 g"),
            FoodItem(name="Salmon Fillet", calories_per_100g=208, protein_per_100g=20.4, carbs_per_100g=0.0, fat_per_100g=13.4, serving_size="100 g"),
            FoodItem(name="Sweet Potato (Baked)", calories_per_100g=90, protein_per_100g=2.0, carbs_per_100g=20.7, fat_per_100g=0.2, serving_size="100 g"),
            FoodItem(name="Almonds", calories_per_100g=579, protein_per_100g=21.2, carbs_per_100g=21.6, fat_per_100g=49.9, serving_size="100 g"),
        ]
        db.session.add_all(foods)

    if Exercise.query.first() is None:
        exercises = [
            Exercise(name="Barbell Bench Press", muscle_group="Chest", description="Compound horizontal press targeting chest, front delts, and triceps."),
            Exercise(name="Incline Dumbbell Press", muscle_group="Chest", description="Upper-chest focused pressing movement on a 30-degree bench."),
            Exercise(name="Cable Crossover Fly", muscle_group="Chest", description="Isolation fly movement emphasizing chest adduction."),
            Exercise(name="Barbell Back Squat", muscle_group="Legs", description="Compound lower-body lift targeting quads, glutes, and core."),
            Exercise(name="Romanian Deadlift", muscle_group="Legs", description="Hip-hinge movement targeting hamstrings and glutes."),
            Exercise(name="Pull-Up", muscle_group="Back", description="Vertical pulling bodyweight exercise for lats and biceps."),
            Exercise(name="Barbell Bent-Over Row", muscle_group="Back", description="Horizontal pull strengthening mid-back and lats."),
            Exercise(name="Overhead Barbell Press", muscle_group="Shoulders", description="Vertical press targeting anterior and lateral deltoids."),
            Exercise(name="Dumbbell Bicep Curl", muscle_group="Arms", description="Isolation elbow flexion targeting biceps."),
            Exercise(name="Tricep Rope Pushdown", muscle_group="Arms", description="Cable isolation extension targeting triceps."),
        ]
        db.session.add_all(exercises)

    db.session.commit()

    if User.query.filter_by(email="demo@kinetic.app").first() is None:
        demo = User(
            name="Alex Morgan",
            email="demo@kinetic.app",
            age=21,
            height_cm=180.0,
            weight_kg=78.4,
            gender="Male",
            role="user",
        )
        demo.set_password("Demo1234!")
        db.session.add(demo)
        db.session.flush()

        db.session.add(Goal(user_id=demo.id, target_calories=2200, target_weight=76.0, weekly_workouts=4))
        db.session.add(WeightLog(user_id=demo.id, weight_kg=78.4))

        # Seed a sample meal & workout for today so dashboard looks alive immediately
        chicken = FoodItem.query.filter_by(name="Grilled Chicken Breast").first()
        rice = FoodItem.query.filter_by(name="Brown Rice (Cooked)").first()
        if chicken and rice:
            lunch = Meal(user_id=demo.id, meal_type="Lunch", log_date=date.today())
            db.session.add(lunch)
            db.session.flush()
            db.session.add(MealItem(meal_id=lunch.id, food_item_id=chicken.id, quantity_grams=200, computed_calories=330))
            db.session.add(MealItem(meal_id=lunch.id, food_item_id=rice.id, quantity_grams=250, computed_calories=280))

        bench = Exercise.query.filter_by(name="Barbell Bench Press").first()
        if bench:
            w1 = Workout(user_id=demo.id, title="Push Day A", date=date.today() - timedelta(days=1), duration_minutes=52, notes="Solid bench session.")
            w2 = Workout(user_id=demo.id, title="Leg Day", date=date.today(), duration_minutes=48, notes="Felt strong.")
            db.session.add_all([w1, w2])
            db.session.flush()
            db.session.add(WorkoutEntry(workout_id=w1.id, exercise_id=bench.id, sets=3, reps=8, weight_kg=80.0))
            db.session.add(WorkoutEntry(workout_id=w2.id, exercise_id=bench.id, sets=3, reps=10, weight_kg=70.0))

        db.session.commit()

    if User.query.filter_by(email="admin@kinetic.app").first() is None:
        admin = User(
            name="Admin User",
            email="admin@kinetic.app",
            age=28,
            height_cm=175.0,
            weight_kg=72.0,
            gender="Male",
            role="admin",
        )
        admin.set_password("Admin1234!")
        db.session.add(admin)
        db.session.commit()
