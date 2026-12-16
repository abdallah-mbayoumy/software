from models import db, User, Exercise, Routine, RoutineExercise


def test_register_rejects_weak_password_and_accepts_strong(client, app):
    # Weak passwords rejected (FR-01)
    for bad_pw in ["short1", "alllowercase1", "ALLUPPERCASE1", "NoDigitsHere"]:
        resp = client.post(
            "/register",
            data={"name": "Weak User", "email": "weak@kinetic.app", "password": bad_pw},
            follow_redirects=True,
        )
        assert b"strong password" in resp.data.lower()
        with app.app_context():
            assert User.query.filter_by(email="weak@kinetic.app").first() is None

    # Strong password accepted
    resp = client.post(
        "/register",
        data={"name": "Strong User", "email": "strong@kinetic.app", "password": "StrongPass1"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Account created" in resp.data
    with app.app_context():
        assert User.query.filter_by(email="strong@kinetic.app").first() is not None


def test_login_lockout_after_five_failed_attempts(client, app):
    # 4 failed attempts -> invalid credentials, not locked yet
    for _ in range(4):
        resp = client.post(
            "/login",
            data={"email": "demo@kinetic.app", "password": "WrongPassword1"},
        )
        assert resp.status_code == 200
        assert b"Invalid email or password" in resp.data

    # 5th consecutive failed attempt -> 15-minute lockout (FR-02)
    resp = client.post(
        "/login",
        data={"email": "demo@kinetic.app", "password": "WrongPassword1"},
    )
    assert resp.status_code == 423
    assert b"Account locked for 15 minutes" in resp.data

    # Even correct password is blocked while locked
    resp = client.post(
        "/login",
        data={"email": "demo@kinetic.app", "password": "Demo1234!"},
    )
    assert resp.status_code == 423
    assert b"temporarily locked" in resp.data


def test_create_custom_routine_with_ordered_exercises(auth_client, app):
    with app.app_context():
        exs = Exercise.query.order_by(Exercise.id.asc()).limit(2).all()
        ex1_id, ex2_id = exs[0].id, exs[1].id

    resp = auth_client.post(
        "/routines/create",
        data={
            "name": "Upper Power",
            "exercise_id": [str(ex1_id), str(ex2_id)],
            "sets": ["4", "3"],
            "reps": ["6", "12"],
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Upper Power" in resp.data

    with app.app_context():
        routine = Routine.query.filter_by(name="Upper Power").first()
        assert routine is not None
        assert routine.is_public is False
        items = (
            RoutineExercise.query.filter_by(routine_id=routine.id)
            .order_by(RoutineExercise.position.asc())
            .all()
        )
        assert len(items) == 2
        assert items[0].position == 1 and items[0].sets == 4 and items[0].reps == 6
        assert items[1].position == 2 and items[1].sets == 3 and items[1].reps == 12


def test_routine_publish_toggle_and_ownership_protection(client, app):
    # Create a routine owned by demo user
    with app.app_context():
        demo = User.query.filter_by(email="demo@kinetic.app").first()
        ex = Exercise.query.first()
        r = Routine(author_id=demo.id, name="Demo Split", is_public=False)
        db.session.add(r)
        db.session.flush()
        db.session.add(
            RoutineExercise(routine_id=r.id, exercise_id=ex.id, position=1, sets=3, reps=10)
        )
        db.session.commit()
        rid = r.id

    # Admin (different user) cannot toggle or delete demo's routine
    client.post("/login", data={"email": "admin@kinetic.app", "password": "Admin1234!"})
    resp = client.post(f"/routines/{rid}/toggle-publish")
    assert resp.status_code == 403

    # Log in as demo (owner) and toggle publish ON
    client.get("/logout")
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    resp = client.post(f"/routines/{rid}/toggle-publish", follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        assert db.session.get(Routine, rid).is_public is True
