from models import db, FoodItem, Exercise, Routine, Report, AuditLog, User


def test_non_admin_denied_admin_console(auth_client):
    resp = auth_client.get("/admin/", follow_redirects=True)
    assert resp.status_code == 200
    assert b"Administrator access required" in resp.data


def test_admin_add_and_archive_food(app, admin_client):
    resp = admin_client.post(
        "/admin/foods/add",
        data={
            "name": "Quinoa Cooked",
            "calories_per_100g": "120",
            "protein_per_100g": "4.4",
            "serving_size": "100 g",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        food = FoodItem.query.filter_by(name="Quinoa Cooked").first()
        assert food is not None and food.is_archived is False
        food_id = food.id

    admin_client.post(f"/admin/foods/{food_id}/archive", follow_redirects=True)
    with app.app_context():
        food = db.session.get(FoodItem, food_id)
        assert food.is_archived is True
        assert AuditLog.query.filter_by(action="ARCHIVE_FOOD", target_id=food_id).first() is not None


def test_admin_add_and_archive_exercise(app, admin_client):
    resp = admin_client.post(
        "/admin/exercises/add",
        data={
            "name": "Kettlebell Swing",
            "muscle_group": "Legs",
            "description": "Explosive hip-hinge kettlebell movement.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        ex = Exercise.query.filter_by(name="Kettlebell Swing").first()
        assert ex is not None and ex.is_archived is False
        ex_id = ex.id

    admin_client.post(f"/admin/exercises/{ex_id}/archive", follow_redirects=True)
    with app.app_context():
        ex = db.session.get(Exercise, ex_id)
        assert ex.is_archived is True


def test_admin_hide_reported_routine_logs_audit(app, admin_client):
    with app.app_context():
        demo = User.query.filter_by(email="demo@kinetic.app").first()
        routine = Routine(author_id=demo.id, name="Unsafe Extreme Plan", is_public=True)
        db.session.add(routine)
        db.session.flush()
        report = Report(
            reporter_id=demo.id,
            target_type="Routine",
            target_id=routine.id,
            reason="Unsafe advice",
            status="PENDING",
        )
        db.session.add(report)
        db.session.commit()
        rep_id, routine_id = report.id, routine.id

    resp = admin_client.post(
        f"/admin/report/{rep_id}/resolve",
        data={"action": "HIDE"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    with app.app_context():
        assert db.session.get(Routine, routine_id).is_public is False
        assert db.session.get(Report, rep_id).status == "RESOLVED"
        assert AuditLog.query.filter_by(action="HIDE_CONTENT", target_id=routine_id).first() is not None
