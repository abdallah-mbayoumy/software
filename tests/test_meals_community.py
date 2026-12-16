from models import db, User, FoodItem, MealItem, Exercise, Routine, RoutineExercise, Rating, Report


def test_edit_meal_item_recalculates_calories_and_blocks_other_user(client, app):
    # Log in as demo and log a meal item (100g)
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    with app.app_context():
        food = FoodItem.query.filter_by(is_archived=False).first()
        food_id = food.id
        cal_per_100g = food.calories_per_100g

    client.post(
        "/meals/",
        data={"meal_type": "Lunch", "food_item_id": food_id, "quantity_grams": "100"},
    )
    with app.app_context():
        item = MealItem.query.order_by(MealItem.id.desc()).first()
        item_id = item.id
        assert item.computed_calories == cal_per_100g

    # Edit portion to 250g -> calories recalculated (FR-12)
    resp = client.post(
        f"/meals/item/{item_id}/edit",
        data={"quantity_grams": "250"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        updated = db.session.get(MealItem, item_id)
        assert updated.quantity_grams == 250.0
        assert updated.computed_calories == int(round(2.5 * cal_per_100g))

    # Another user cannot edit demo's meal item
    client.get("/logout")
    client.post("/login", data={"email": "admin@kinetic.app", "password": "Admin1234!"})
    resp = client.post(f"/meals/item/{item_id}/edit", data={"quantity_grams": "50"})
    assert resp.status_code == 403


def test_community_browse_search_and_clone_routine(client, app):
    # Create a public routine authored by admin
    with app.app_context():
        admin = User.query.filter_by(email="admin@kinetic.app").first()
        exs = Exercise.query.order_by(Exercise.id.asc()).limit(2).all()
        r = Routine(author_id=admin.id, name="Full Body Express", is_public=True)
        db.session.add(r)
        db.session.flush()
        db.session.add(RoutineExercise(routine_id=r.id, exercise_id=exs[0].id, position=1, sets=3, reps=10))
        db.session.add(RoutineExercise(routine_id=r.id, exercise_id=exs[1].id, position=2, sets=4, reps=8))
        db.session.commit()
        rid = r.id

    # Demo user searches Community Hub and clones routine (FR-18)
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    resp = client.get("/community/?q=Express")
    assert resp.status_code == 200
    assert b"Full Body Express" in resp.data

    resp = client.post(f"/community/routine/{rid}/clone", follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        demo = User.query.filter_by(email="demo@kinetic.app").first()
        cloned = Routine.query.filter_by(author_id=demo.id, name="Full Body Express (Cloned)").first()
        assert cloned is not None
        assert cloned.is_public is False
        assert len(cloned.exercises) == 2


def test_community_rating_upsert_and_block_self_rating(client, app):
    with app.app_context():
        admin = User.query.filter_by(email="admin@kinetic.app").first()
        r = Routine(author_id=admin.id, name="Admin Strength", is_public=True)
        db.session.add(r)
        db.session.commit()
        rid = r.id

    # Admin cannot self-rate (FR-19)
    client.post("/login", data={"email": "admin@kinetic.app", "password": "Admin1234!"})
    resp = client.post(f"/community/routine/{rid}/rate", data={"score": "5", "comment": "Mine"})
    assert resp.status_code == 403

    # Demo user rates 4 stars, then updates to 5 stars (upsert, single rating per user)
    client.get("/logout")
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    client.post(f"/community/routine/{rid}/rate", data={"score": "4", "comment": "Good"})
    client.post(f"/community/routine/{rid}/rate", data={"score": "5", "comment": "Great!"})

    with app.app_context():
        ratings = Rating.query.filter_by(routine_id=rid).all()
        assert len(ratings) == 1
        assert ratings[0].score == 5
        assert ratings[0].comment == "Great!"


def test_community_report_routine_and_block_duplicate(client, app):
    with app.app_context():
        admin = User.query.filter_by(email="admin@kinetic.app").first()
        r = Routine(author_id=admin.id, name="Suspicious Routine", is_public=True)
        db.session.add(r)
        db.session.commit()
        rid = r.id

    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    resp1 = client.post(
        f"/community/routine/{rid}/report",
        data={"reason": "Spam content"},
        follow_redirects=True,
    )
    assert resp1.status_code == 200
    assert b"Report submitted" in resp1.data

    # Duplicate pending report is blocked
    resp2 = client.post(
        f"/community/routine/{rid}/report",
        data={"reason": "Spam again"},
        follow_redirects=True,
    )
    assert b"already submitted" in resp2.data
    with app.app_context():
        assert Report.query.filter_by(target_type="ROUTINE", target_id=rid).count() == 1
