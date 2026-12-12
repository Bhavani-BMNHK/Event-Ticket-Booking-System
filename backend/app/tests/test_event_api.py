from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.main import app
from app.database import Base, get_db
from app.models import User, Event
from app.security import hash_password, create_access_token


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def users():
    db = TestingSessionLocal()

    admin = User(
        name="Admin",
        email="admin@example.com",
        hashed_password=hash_password("Admin@123"),
        role="admin",
    )

    normal_user = User(
        name="Normal User",
        email="user@example.com",
        hashed_password=hash_password("User@123"),
        role="user",
    )

    db.add_all([admin, normal_user])
    db.commit()

    db.refresh(admin)
    db.refresh(normal_user)

    admin_token = create_access_token(
        {"sub": str(admin.id), "role": "admin"}
    )

    user_token = create_access_token(
        {"sub": str(normal_user.id), "role": "user"}
    )

    db.close()

    return {
        "admin_token": admin_token,
        "user_token": user_token,
    }


def test_admin_can_create_event(client, users):
    event_data = {
        "title": "Python Conference",
        "description": "A Python developer conference",
        "event_code": "PYTHON2026",
        "location": "Bengaluru",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "price": 500,
        "total_seats": 100,
    }

    response = client.post(
        "/api/events",
        json=event_data,
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Python Conference"


def test_normal_user_cannot_create_event(client, users):
    response = client.post(
        "/api/events",
        json={},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_event(client):
    response = client.post("/api/events", json={})

    assert response.status_code == 401


def test_list_upcoming_events(client, users):
    event_data = {
        "title": "Python Conference",
        "description": "Python developer event",
        "event_code": "PYTHON2027",
        "location": "Bengaluru",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "price": 500,
        "total_seats": 100,
    }

    client.post(
        "/api/events",
        json=event_data,
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    response = client.get("/api/events")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Python Conference"


def test_search_events(client, users):
    event_data = {
        "title": "Python Conference",
        "description": "Python developer event",
        "event_code": "PYTHON2028",
        "location": "Bengaluru",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "price": 500,
        "total_seats": 100,
    }

    client.post(
        "/api/events",
        json=event_data,
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    response = client.get("/api/events/search?q=Python")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Python Conference"


def test_admin_can_update_event(client, users):
    event_data = {
        "title": "Python Conference",
        "description": "Python event",
        "event_code": "PYTHON2030",
        "location": "Bengaluru",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "price": 500,
        "total_seats": 100,
    }

    create_response = client.post(
        "/api/events",
        json=event_data,
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/events/{event_id}",
        json={"title": "Updated Python Conference"},
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Updated Python Conference"


def test_normal_user_cannot_update_event(client, users):
    response = client.put(
        "/api/events/1",
        json={"title": "Updated Event"},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 403


def test_admin_can_delete_event(client, users):
    event = {
        "title": "Python Conference",
        "description": "Python event",
        "event_code": "PYTHON101",
        "location": "Bengaluru",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=10)).isoformat(),
        "price": 500,
        "total_seats": 100,
    }

    create_response = client.post(
        "/api/events/",
        json=event,
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    event_id = create_response.json()["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Event deleted successfully"

    # Confirm that the event no longer exists in the listing.
    list_response = client.get("/api/events/")
    assert all(item["id"] != event_id for item in list_response.json())


def test_normal_user_cannot_delete_event(client, users):
    response = client.delete(
        "/api/events/1",
        headers={"Authorization": f"Bearer {users['user_token']}"},
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_delete_event(client):
    response = client.delete("/api/events/1")

    assert response.status_code == 401


def test_admin_can_add_seats(client, users):
    event = {
        "title": "Python Conference",
        "description": "Python event",
        "event_code": "PYTHON101",
        "location": "Bengaluru",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=10)).isoformat(),
        "price": 500,
        "total_seats": 100,
    }

    create_response = client.post(
        "/api/events/",
        json=event,
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    event_id = create_response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    assert response.status_code == 200
    assert response.json()["total_seats"] == 150
    assert response.json()["available_seats"] == 150


def test_normal_user_cannot_add_seats(client, users):
    response = client.post(
        "/api/events/1/add-seats",
        json={"seats": 50},
        headers={"Authorization": f"Bearer {users['user_token']}"},
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_add_seats(client):
    response = client.post(
        "/api/events/1/add-seats",
        json={"seats": 50},
    )

    assert response.status_code == 401


def test_add_seats_to_nonexistent_event(client, users):
    response = client.post(
        "/api/events/999/add-seats",
        json={"seats": 50},
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize("seats", [0, -5])
def test_add_invalid_seat_count(client, users, seats):
    response = client.post(
        "/api/events/1/add-seats",
        json={"seats": seats},
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    assert response.status_code == 422



def test_add_seats_preserves_existing_bookings(client, users):
    event = {
        "title": "Python Conference",
        "description": "Python event",
        "event_code": "PYTHON101",
        "location": "Bengaluru",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=10)
        ).isoformat(),
        "price": 500,
        "total_seats": 100,
    }

    create_response = client.post(
        "/api/events/",
        json=event,
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    event_id = create_response.json()["id"]

    # Simulate 20 already-booked seats.
    db = TestingSessionLocal()
    event_record = db.query(Event).filter(Event.id == event_id).first()
    event_record.available_seats = 80
    db.commit()
    db.close()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers={"Authorization": f"Bearer {users['admin_token']}"},
    )

    assert response.status_code == 200
    assert response.json()["total_seats"] == 150
    assert response.json()["available_seats"] == 130
