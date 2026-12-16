from models import db, WaterLog, BodyMeasurement


def test_water_intake_logging_and_daily_total(auth_client, app):
    # Invalid amount rejected
    r_bad = auth_client.post("/wellness/water", data={"amount_ml": "-50"}, follow_redirects=True)
    assert b"between 1 and 5,000" in r_bad.data

    # Log 250 mL + 500 mL -> 750 mL total (FR-23)
    auth_client.post("/wellness/water", data={"amount_ml": "250"}, follow_redirects=True)
    r = auth_client.post("/wellness/water", data={"amount_ml": "500"}, follow_redirects=True)
    assert r.status_code == 200 and b"750" in r.data


def test_water_log_delete_and_ownership_block(client, app):
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    client.post("/wellness/water", data={"amount_ml": "300"})
    with app.app_context():
        wid = WaterLog.query.order_by(WaterLog.id.desc()).first().id

    # Admin cannot delete demo's water log
    client.get("/logout")
    client.post("/login", data={"email": "admin@kinetic.app", "password": "Admin1234!"})
    assert client.post(f"/wellness/water/{wid}/delete").status_code == 403

    # Demo can delete own water log
    client.get("/logout")
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    r = client.post(f"/wellness/water/{wid}/delete", follow_redirects=True)
    assert r.status_code == 200 and b"Water entry deleted" in r.data


def test_body_measurement_logging_and_validation(auth_client, app):
    # Invalid out-of-range measurement rejected
    r_bad = auth_client.post("/wellness/measurements", data={"waist_cm": "5"}, follow_redirects=True)
    assert b"valid body measurement" in r_bad.data

    # Valid measurement saved (FR-25)
    r = auth_client.post(
        "/wellness/measurements",
        data={"waist_cm": "81.5", "chest_cm": "99.0", "arms_cm": "36.0", "hips_cm": "95.0"},
        follow_redirects=True,
    )
    assert r.status_code == 200 and b"81.5" in r.data
    with app.app_context():
        assert BodyMeasurement.query.count() == 1


def test_body_measurement_delete_and_ownership_block(client, app):
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    client.post("/wellness/measurements", data={"waist_cm": "80.0"})
    with app.app_context():
        mid = BodyMeasurement.query.order_by(BodyMeasurement.id.desc()).first().id

    client.get("/logout")
    client.post("/login", data={"email": "admin@kinetic.app", "password": "Admin1234!"})
    assert client.post(f"/wellness/measurements/{mid}/delete").status_code == 403

    client.get("/logout")
    client.post("/login", data={"email": "demo@kinetic.app", "password": "Demo1234!"})
    r = client.post(f"/wellness/measurements/{mid}/delete", follow_redirects=True)
    assert r.status_code == 200 and b"Measurement deleted" in r.data
