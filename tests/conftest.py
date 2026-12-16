import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


@pytest.fixture()
def app(tmp_path):
    db_path = tmp_path / "test_kinetic.db"
    application = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
            "SECRET_KEY": "test-secret",
        }
    )
    yield application


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth_client(client):
    client.post(
        "/login",
        data={"email": "demo@kinetic.app", "password": "Demo1234!"},
        follow_redirects=True,
    )
    return client


@pytest.fixture()
def admin_client(client):
    client.post(
        "/login",
        data={"email": "admin@kinetic.app", "password": "Admin1234!"},
        follow_redirects=True,
    )
    return client
