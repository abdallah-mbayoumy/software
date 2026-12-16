import json
from app import create_app
from models import User
from patterns.strategies import (
    CalorieCalculatorContext,
    MifflinStJeorStrategy,
    HarrisBenedictStrategy,
)
from patterns.adapters import CSVExporterAdapter, JSONExporterAdapter


def test_app_factory_config_environments(tmp_path):
    dev_app = create_app("development", test_config={"SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'dev.db'}"})
    test_app = create_app("testing", test_config={"SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}"})
    prod_app = create_app("production", test_config={"SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'prod.db'}"})

    assert dev_app.config["DEBUG"] is True and dev_app.config["ENV_NAME"] == "development"
    assert test_app.config["TESTING"] is True and test_app.config["ENV_NAME"] == "testing"
    assert prod_app.config["DEBUG"] is False and prod_app.config["SESSION_COOKIE_SECURE"] is True


def test_strategy_pattern_bmr_tdee_and_route(auth_client, app):
    # Direct Strategy Pattern verification
    ctx = CalorieCalculatorContext(MifflinStJeorStrategy())
    mifflin_res = ctx.compute(75, 175, 22, "Male", "moderate")
    ctx.set_strategy(HarrisBenedictStrategy())
    harris_res = ctx.compute(75, 175, 22, "Male", "moderate")

    assert mifflin_res["strategy"] == "Mifflin-St Jeor"
    assert harris_res["strategy"] == "Harris-Benedict"
    assert mifflin_res["bmr"] != harris_res["bmr"]

    # Route FR-21: calculate & apply as goal
    resp = auth_client.post(
        "/tools/calculator",
        data={
            "weight_kg": "75",
            "height_cm": "175",
            "age": "22",
            "gender": "Male",
            "strategy": "mifflin",
            "activity_level": "moderate",
            "apply_goal": "1",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Applied" in resp.data
    with app.app_context():
        demo = User.query.filter_by(email="demo@kinetic.app").first()
        assert demo.get_active_goal().target_calories == mifflin_res["tdee"]


def test_adapter_pattern_csv_and_json_export(auth_client):
    # Direct Adapter Pattern verification
    sample = [{"date": "2026-12-16", "title": "Push", "calories": 500}]
    csv_payload, csv_mime, csv_ext = CSVExporterAdapter().export(sample)
    json_payload, json_mime, json_ext = JSONExporterAdapter().export(sample)

    assert "date,title,calories" in csv_payload and csv_mime == "text/csv" and csv_ext == "csv"
    assert json.loads(json_payload)["count"] == 1 and json_mime == "application/json" and json_ext == "json"

    # Route FR-22: export workouts CSV & meals JSON
    r_csv = auth_client.get("/tools/export?dataset=workouts&format=csv")
    assert r_csv.status_code == 200
    assert "text/csv" in r_csv.content_type
    assert "kinetic_workouts.csv" in r_csv.headers.get("Content-Disposition", "")

    r_json = auth_client.get("/tools/export?dataset=meals&format=json")
    assert r_json.status_code == 200
    assert "application/json" in r_json.content_type
    assert "records" in json.loads(r_json.data)


def test_tools_require_authentication(client):
    r1 = client.get("/tools/calculator")
    r2 = client.get("/tools/export?dataset=workouts&format=csv")
    assert r1.status_code == 302 and "/login" in r1.headers["Location"]
    assert r2.status_code == 302 and "/login" in r2.headers["Location"]
