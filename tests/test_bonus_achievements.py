from models import Exercise


def test_achievements_page_computes_personal_records(auth_client, app):
    with app.app_context():
        ex = Exercise.query.filter_by(is_archived=False).first()
        ex_id = ex.id

    # Log a heavy lift to set a new PR (FR-24)
    auth_client.post(
        "/workouts/",
        data={
            "title": "PR Day",
            "duration_minutes": "45",
            "exercise_id": [str(ex_id)],
            "sets": ["3"],
            "reps": ["5"],
            "weight_kg": ["120"],
        },
        follow_redirects=True,
    )

    resp = auth_client.get("/achievements/")
    assert resp.status_code == 200
    assert b"120.0 kg" in resp.data
    assert b"Heavy Lifter" in resp.data


def test_achievements_unlocks_badges_across_modules(auth_client, app):
    # Unlock Hydration Hero (2000 mL) and Body Tracker
    auth_client.post("/wellness/water", data={"amount_ml": "2200"})
    auth_client.post("/wellness/measurements", data={"waist_cm": "82.0"})

    resp = auth_client.get("/achievements/")
    assert resp.status_code == 200
    assert b"Hydration Hero" in resp.data
    assert b"Body Tracker" in resp.data
    assert b"Unlocked" in resp.data


def test_achievements_requires_login(client):
    resp = client.get("/achievements/")
    assert resp.status_code == 302 and "/login" in resp.headers["Location"]
