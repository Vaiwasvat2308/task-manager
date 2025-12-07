import pytest
from task_manager.app import create_app
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from task_manager.utils.extentions import db


@pytest.fixture
def app():
    app = create_app()
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["JWT_SECRET_KEY"] = "test-key"

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register_user(client, username="user", password="pass"):
    return client.post("/auth/register", json={"username": username, "password": password})


def login_user(client, username="user", password="pass"):
    resp = client.post(
        "/auth/login", json={"username": username, "password": password})
    return resp.get_json()["access_token"]
