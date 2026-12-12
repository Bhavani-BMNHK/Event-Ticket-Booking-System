
from fastapi.testclient import TestClient
from app.main import app
from app.routers.bookings import router as bookings_router

client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
