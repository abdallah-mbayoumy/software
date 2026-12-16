from datetime import date, timedelta
from models import db, User, Workout, WorkoutEntry, Exercise


def test_edit_workout_updates_volume(app, auth_client):
    with app.app_context():
        demo = User.query.filter_by(email="demo@kinetic.app").first()
        w = Workout.query.filter_by(user_id=demo.id).first()
        w_id = w.id
        entry_id = w.entries[0].id

    resp = auth_client.post(
        f"/workouts/{w_id}/edit",
        data={
            "title": "Updated Push Day",
            "duration_minutes": "60",
            "notes": "PR day",
            f"sets_{entry_id}": "4",
            f"reps_{entry_id}": "10",
            f"weight_{entry_id}": "90",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        updated = db.session.get(Workout, w_id)
        assert updated.title == "Updated Push Day"
        assert updated.total_volume() == 3600.0


def test_edit_other_users_workout_denied(app, client):
    with app.app_context():
        demo = User.query.filter_by(email="demo@kinetic.app").first()
        w_id = Workout.query.filter_by(user_id=demo.id).first().id

    client.post(
        "/login",
        data={"email": "admin@kinetic.app", "password": "Admin1234!"},
        follow_redirects=True,
    )
    resp = client.get(f"/workouts/{w_id}/edit", follow_redirects=True)
    assert resp.status_code == 200
    assert b"Access denied" in resp.data


def test_workout_history_filter_and_pagination(app, auth_client):
    with app.app_context():
        demo = User.query.filter_by(email="demo@kinetic.app").first()
        squat = Exercise.query.filter_by(name="Barbell Back Squat").first()
        for i in range(6):
            w = Workout(user_id=demo.id, title=f"Leg Session {i}", date=date.today() - timedelta(days=i + 2), duration_minutes=40)
            db.session.add(w)
            db.session.flush()
            db.session.add(WorkoutEntry(workout_id=w.id, exercise_id=squat.id, sets=3, reps=8, weight_kg=100.0))
        db.session.commit()

    r1 = auth_client.get("/workouts/?history_muscle=Legs&page=1")
    assert r1.status_code == 200
    assert b"Page 1 / 2" in r1.data

    r2 = auth_client.get("/workouts/?history_muscle=Legs&page=2")
    assert r2.status_code == 200
    assert b"Page 2 / 2" in r2.data


def test_progress_charts_7_30_90_days(auth_client):
    for window in (7, 30, 90):
        resp = auth_client.get(f"/dashboard/progress?days={window}")
        assert resp.status_code == 200
        assert b"Progress Trend Charts" in resp.data
