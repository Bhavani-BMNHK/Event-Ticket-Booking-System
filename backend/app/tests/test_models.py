from app.models import User


def test_user_model_exists():
    assert User is not None


def test_user_model_has_required_fields():
    required_fields = [
        "id",
        "name",
        "email",
        "hashed_password",
        "role",
    ]

    for field in required_fields:
        assert hasattr(User, field)