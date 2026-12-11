
from app.database import Base, SessionLocal, engine, get_db


def test_database_engine():
    assert engine is not None
    assert engine.url.database == "./event_booking.db"


def test_session_creation():
    db = SessionLocal()

    assert db is not None

    db.close()


def test_base_exists():
    assert Base is not None


def test_get_db():
    db_generator = get_db()
    db = next(db_generator)

    assert db is not None

    db_generator.close()

