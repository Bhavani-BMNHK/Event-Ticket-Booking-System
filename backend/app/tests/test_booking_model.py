
from app.models import Booking


def test_booking_model_exists():
    assert Booking is not None


def test_booking_model_has_required_fields():
    required_fields = [
        "id",
        "user_id",
        "event_id",
        "tickets",
        "total_price",
        "booking_date",
        "status",
    ]

    for field in required_fields:
        assert hasattr(Booking, field)
