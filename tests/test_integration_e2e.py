"""Bonus 3: End-to-End Integration Test Suite (app.test_client) & Repository Verification."""
from models import db, User, FoodItem, Exercise, Workout, MealItem, Routine, Report, AuditLog
from repositories import UserRepository, WorkoutRepository, MealRepository, RoutineRepository


def test_e2e_register_login_profile_goal_dashboard_logout(client, app):
    # Register new user
    r = client.post(
        "/register",
        data={"name": "E2E Athlete", "email": "e2e@kinetic.app", "password": "E2ePassword1"},
        follow_redirects=True,
    )
    assert r.status_code == 200 and b"Account created" in r.data

    # Duplicate email rejected
    r_dup = client.post(
        "/register",
        data={"name": "E2E Athlete", "email": "e2e@kinetic.app", "password": "E2ePassword1"},
        follow_redirects=True,
    )
    assert b"already exists" in r_dup.data

    # Login
    r_login = client.post(
        "/login",
        data={"email": "e2e@kinetic.app", "password": "E2ePassword1"},
        follow_redirects=True,
    )
    assert r_login.status_code == 200 and b"Welcome back" in r_login.data

    # Update profile & BMI
    r_prof = client.post(
        "/profile",
        data={
            "form_type": "profile",
            "name": "E2E Updated",
            "age": "24",
            "height_cm": "180",
            "weight_kg": "78",
            "gender": "Male",
        },
        follow_redirects=True,
    )
    assert r_prof.status_code == 200 and b"BMI recalculated" in r_prof.data

    # Invalid goal rejected, valid goal saved
    r_bad_goal = client.post(
        "/profile",
        data={"form_type": "goals", "target_calories": "100", "weekly_workouts": "4"},
        follow_redirects=True,
    )
    assert b"between 500 and 10,000" in r_bad_goal.data

    r_goal = client.post(
        "/profile",
        data={"form_type": "goals", "target_calories": "2400", "target_weight": "75", "weekly_workouts": "5"},
        follow_redirects=True,
    )
    assert b"Fitness goals saved" in r_goal.data

    # Dashboard + past week navigation
    assert client.get("/dashboard/").status_code == 200
    assert client.get("/dashboard/?week_offset=-1").status_code == 200
    assert client.get("/").status_code == 302

    # Logout
    r_out = client.get("/logout", follow_redirects=True)
    assert r_out.status_code == 200 and b"logged out" in r_out.data


def test_e2e_meal_logging_budget_alert_edit_delete(auth_client, app):
    with app.app_context():
        food = FoodItem.query.filter_by(is_archived=False).first()
        fid = food.id

    # Invalid meal submission
    r_bad = auth_client.post(
        "/meals/",
        data={"meal_type": "Lunch", "food_item_id": fid, "quantity_grams": "-10"},
        follow_redirects=True,
    )
    assert b"valid food item" in r_bad.data

    # Log large meal to trigger over-budget alert
    r_add = auth_client.post(
        "/meals/",
        data={"meal_type": "Dinner", "food_item_id": fid, "quantity_grams": "2000"},
        follow_redirects=True,
    )
    assert r_add.status_code == 200 and b"Daily target exceeded" in r_add.data

    # Search catalog
    assert auth_client.get("/meals/?q=Chicken").status_code == 200

    with app.app_context():
        item_id = MealItem.query.order_by(MealItem.id.desc()).first().id

    # Invalid edit portion
    r_bad_edit = auth_client.post(
        f"/meals/item/{item_id}/edit", data={"quantity_grams": "0"}, follow_redirects=True
    )
    assert b"positive number" in r_bad_edit.data

    # Valid delete
    r_del = auth_client.post(f"/meals/item/{item_id}/delete", follow_redirects=True)
    assert r_del.status_code == 200 and b"Food item removed" in r_del.data


def test_e2e_workout_create_edit_delete_flow(auth_client, app):
    with app.app_context():
        ex = Exercise.query.filter_by(is_archived=False).first()
        ex_id = ex.id

    # Create workout
    r_create = auth_client.post(
        "/workouts/",
        data={
            "title": "Integration Pull Day",
            "duration_minutes": "50",
            "notes": "Felt strong",
            "exercise_id": [str(ex_id)],
            "sets": ["4"],
            "reps": ["10"],
            "weight_kg": ["60"],
        },
        follow_redirects=True,
    )
    assert r_create.status_code == 200 and b"Integration Pull Day" in r_create.data

    with app.app_context():
        wo = Workout.query.filter_by(title="Integration Pull Day").first()
        wid = wo.id

    # GET edit page & delete workout
    assert auth_client.get(f"/workouts/{wid}/edit").status_code == 200
    r_del = auth_client.post(f"/workouts/{wid}/delete", follow_redirects=True)
    assert r_del.status_code == 200
    with app.app_context():
        assert db.session.get(Workout, wid) is None


def test_e2e_routine_community_and_admin_moderation(client, app):
    with app.app_context():
        ex = Exercise.query.filter_by(is_archived=False).first()
        ex_id = ex.id

    # Demo creates & publishes a routine
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    client.post(
        "/routines/create",
        data={
            "name": "E2E Community Split",
            "is_public": "on",
            "exercise_id": [str(ex_id)],
            "sets": ["3"],
            "reps": ["12"],
        },
        follow_redirects=True,
    )
    # Invalid routine creation (empty name)
    r_empty = client.post("/routines/create", data={"name": ""}, follow_redirects=True)
    assert b"Routine name is required" in r_empty.data

    with app.app_context():
        rid = Routine.query.filter_by(name="E2E Community Split").first().id

    # Own routine clone returns info
    r_own = client.post(f"/community/routine/{rid}/clone", follow_redirects=True)
    assert b"already own" in r_own.data

    # Admin logs in, filters community, clones, rates, reports, and resolves report
    client.get("/logout")
    client.post("/login", data={"email": "admin@kinetic.app", "password": "Admin1234!"})
    assert client.get(f"/community/?muscle_group={ex.muscle_group}").status_code == 200
    client.post(f"/community/routine/{rid}/clone", follow_redirects=True)
    client.post(f"/community/routine/{rid}/rate", data={"score": "5", "comment": "Solid"}, follow_redirects=True)
    client.post(f"/community/routine/{rid}/report", data={"reason": "Check review"}, follow_redirects=True)

    with app.app_context():
        rep = Report.query.filter_by(target_id=rid).first()
        rep_id = rep.id

    # Admin dismisses report via Admin Console
    r_res = client.post(
        f"/admin/reports/{rep_id}/resolve", data={"action": "DISMISS"}, follow_redirects=True
    )
    assert r_res.status_code == 200
    with app.app_context():
        assert AuditLog.query.filter_by(target_id=rid).count() >= 1


def test_repository_layer_direct_operations(app):
    with app.app_context():
        u_repo = UserRepository()
        w_repo = WorkoutRepository()
        m_repo = MealRepository()
        r_repo = RoutineRepository()

        demo = u_repo.get_by_email("demo@kinetic.app")
        assert demo is not None
        assert len(w_repo.list_for_user(demo.id)) >= 1
        assert len(w_repo.list_muscle_groups()) >= 1
        assert len(m_repo.list_active_foods("Chicken")) >= 1
        assert r_repo.list_by_author(demo.id) is not None
