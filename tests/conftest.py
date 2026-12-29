"""Tests use their own temporary database and a fixed fake model."""
import os
import tempfile
from pathlib import Path

# Set before the app is imported, so real data is never touched.
os.environ["DATABASE_URL"] = f"sqlite:///{(Path(tempfile.mkdtemp()) / 'test.db').as_posix()}"
os.environ["SECRET_KEY"] = "test-only-secret"
os.environ.pop("HTTPS_ONLY", None)

import pytest
from fastapi.testclient import TestClient

from backend import services
from backend.database import Base, SessionLocal, engine
from backend.main import app
from backend.models import User
from backend.security import hash_password

PASSWORD = "test-password-123"


@pytest.fixture(autouse=True)
def fresh_database(monkeypatch):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    # Deterministic model: the tests do not depend on training results.
    monkeypatch.setattr(services, "predict_category", lambda text: "ui")
    with SessionLocal() as db:
        for name, role in [("rep", "reporter"), ("rev", "reviewer"), ("dev", "developer")]:
            db.add(User(username=name, role=role, password_hash=hash_password(PASSWORD)))
        db.commit()


@pytest.fixture
def anonymous():
    return TestClient(app)


@pytest.fixture
def login():
    def make(name):
        client = TestClient(app)
        response = client.post("/ui/login", data={"username": name, "password": PASSWORD})
        assert "Log out" in response.text
        return client

    return make
