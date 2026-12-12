import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import User


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


def signup(client, email):
    body = {"email": email, "password": "password123"}
    token = client.post("/api/auth/register", json=body).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user(client):
    return signup(client, "user@example.com")


@pytest.fixture
def admin(client):
    headers = signup(client, "admin@example.com")
    with SessionLocal() as db:
        db.query(User).filter_by(email="admin@example.com").update({"is_admin": True})
        db.commit()
    return headers


def event_data(code="EVT1", days=5, **changes):
    starts = datetime.now(timezone.utc) + timedelta(days=days)
    return {"code": code, "name": "Rock Night", "venue": "Palace Grounds",
            "category": "concert", "starts_at": starts.isoformat(),
            "price": 500, "seats": 10, **changes}


@pytest.fixture
def event(client, admin):
    return client.post("/api/events", json=event_data(), headers=admin).json()
