from app.models import Event


def test_event_model_exists():
    assert Event is not None


def test_event_model_has_required_fields():
    required_fields = [
        "id",
        "title",
        "description",
        "event_code",
        "location",
        "event_date",
        "price",
        "total_seats",
        "available_seats",
        "created_by",
        "created_at",
    ]

    for field in required_fields:
        assert hasattr(Event, field)