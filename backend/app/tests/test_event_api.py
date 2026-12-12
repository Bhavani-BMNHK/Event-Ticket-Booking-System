
from datetime import datetime, timedelta, timezone
from app.models import User, Event, Booking
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models import User, Event
from app.security import hash_password, create_access_token


# --------------------------------------------------
# TEST DATABASE CONFIGURATION
# --------------------------------------------------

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


# --------------------------------------------------
# FIXTURES
# --------------------------------------------------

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


# --------------------------------------------------
# EVENT CREATION TESTS
# --------------------------------------------------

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


# --------------------------------------------------
# EVENT LISTING AND SEARCH TESTS
# --------------------------------------------------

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


# --------------------------------------------------
# EVENT UPDATE TESTS
# --------------------------------------------------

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


# --------------------------------------------------
# EVENT DELETE TESTS
# --------------------------------------------------

def test_admin_can_delete_event(client, users):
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Event deleted successfully"

    list_response = client.get("/api/events/")
    assert all(
        item["id"] != event_id
        for item in list_response.json()
    )


def test_normal_user_cannot_delete_event(client, users):
    response = client.delete(
        "/api/events/1",
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_delete_event(client):
    response = client.delete("/api/events/1")

    assert response.status_code == 401


# --------------------------------------------------
# ADD SEATS TESTS
# --------------------------------------------------

def test_admin_can_add_seats(client, users):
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json()["total_seats"] == 150
    assert response.json()["available_seats"] == 150


def test_normal_user_cannot_add_seats(client, users):
    response = client.post(
        "/api/events/1/add-seats",
        json={"seats": 50},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert response.status_code == 404


@pytest.mark.parametrize("seats", [0, -5])
def test_add_invalid_seat_count(client, users, seats):
    response = client.post(
        "/api/events/1/add-seats",
        json={"seats": seats},
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    # Simulate 20 already-booked seats.
    db = TestingSessionLocal()

    try:
        event_record = db.query(Event).filter(
            Event.id == event_id
        ).first()

        event_record.available_seats = 80
        db.commit()

    finally:
        db.close()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json()["total_seats"] == 150
    assert response.json()["available_seats"] == 130


# --------------------------------------------------
# BOOKING TESTS
# --------------------------------------------------

def test_user_can_book_tickets(client, users):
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 201
    assert response.json()["tickets"] == 2
    assert response.json()["total_price"] == 1000
    assert response.json()["status"] == "confirmed"


def test_booking_more_tickets_than_available(client, users):
    event = {
        "title": "Python Conference",
        "description": "Python event",
        "event_code": "PYTHON101",
        "location": "Bengaluru",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=10)
        ).isoformat(),
        "price": 500,
        "total_seats": 2,
    }

    create_response = client.post(
        "/api/events/",
        json=event,
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 3},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough seats available"


def test_unauthenticated_user_cannot_book_tickets(client, users):
    response = client.post(
        "/api/events/1/book",
        json={"tickets": 2},
    )

    assert response.status_code == 401


# --------------------------------------------------
# ADDITIONAL BOOKING VALIDATION TESTS
# --------------------------------------------------

def test_booking_nonexistent_event(client, users):
    response = client.post(
        "/api/events/999/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_booking_past_event(client, users):
    db = TestingSessionLocal()

    normal_user = db.query(User).filter(
        User.email == "user@example.com"
    ).first()

    past_event = Event(
        title="Past Python Conference",
        description="Past event",
        event_code="PAST2026",
        location="Bengaluru",
        event_date=(
            datetime.now(timezone.utc) - timedelta(days=1)
        ),
        price=500,
        total_seats=100,
        available_seats=100,
        created_by=normal_user.id,
    )

    db.add(past_event)
    db.commit()
    db.refresh(past_event)

    event_id = past_event.id
    db.close()

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot book tickets for past events"


@pytest.mark.parametrize("tickets", [0, -1])
def test_booking_invalid_ticket_count(client, users, tickets):
    response = client.post(
        "/api/events/1/book",
        json={"tickets": tickets},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 422


def test_booking_reduces_available_seats(client, users):
    event = {
        "title": "Python Conference",
        "description": "Python event",
        "event_code": "SEATS2026",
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 201

    db = TestingSessionLocal()

    try:
        event_record = db.query(Event).filter(
            Event.id == event_id
        ).first()

        assert event_record.available_seats == 98

    finally:
        db.close()


def test_user_can_view_own_bookings(client, users):
    event = {
        "title": "Python Conference",
        "description": "Python event",
        "event_code": "MYBOOKING101",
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert create_response.status_code == 201
    event_id = create_response.json()["id"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert booking_response.status_code == 201

    response = client.get(
        "/api/bookings/me",
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_id"] == event_id
    assert response.json()[0]["tickets"] == 2
    assert response.json()[0]["total_price"] == 1000
    assert response.json()[0]["status"] == "confirmed"
    assert response.json()[0]["event_title"] == "Python Conference"


def test_unauthenticated_user_cannot_view_bookings(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401


def test_user_can_cancel_own_booking(client, users):
    event = {
        "title": "Cancellation Conference",
        "description": "Test cancellation",
        "event_code": "CANCEL101",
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    # Verify that seats are restored
    event_response = client.get("/api/events/")

    booked_event = next(
        item for item in event_response.json()
        if item["id"] == event_id
    )

    assert booked_event["available_seats"] == 100


def test_user_cannot_cancel_another_users_booking(client, users):
    event = {
        "title": "Ownership Conference",
        "description": "Test ownership",
        "event_code": "OWNER101",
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    booking_id = booking_response.json()["id"]

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    assert response.status_code == 403


def test_user_cannot_cancel_booking_twice(client, users):
    event = {
        "title": "Double Cancel Conference",
        "description": "Test double cancellation",
        "event_code": "DOUBLE101",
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
        headers={
            "Authorization": f"Bearer {users['admin_token']}"
        },
    )

    event_id = create_response.json()["id"]

    booking_response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    booking_id = booking_response.json()["id"]

    headers = {
        "Authorization": f"Bearer {users['user_token']}"
    }

    first_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=headers,
    )

    second_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=headers,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_unauthenticated_user_cannot_cancel_booking(client):
    response = client.post("/api/bookings/1/cancel")

    assert response.status_code == 401


def test_cancel_nonexistent_booking(client, users):
    response = client.post(
        "/api/bookings/9999/cancel",
        headers={
            "Authorization": f"Bearer {users['user_token']}"
        },
    )

    assert response.status_code == 404
