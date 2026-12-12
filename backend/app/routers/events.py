
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Event, User
from app.schemas import EventCreate
from app.dependencies import get_admin_user


router = APIRouter(prefix="/api/events", tags=["Events"])


# Convert event database object into a response dictionary
def event_to_dict(event):
    return {
        "id": event.id,
        "title": event.title,
        "description": event.description,
        "event_code": event.event_code,
        "location": event.location,
        "event_date": event.event_date,
        "price": event.price,
        "total_seats": event.total_seats,
        "available_seats": event.available_seats,
        "created_by": event.created_by,
    }


# Create a new event (Admin only)
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    existing_event = db.query(Event).filter(
        Event.event_code == event_data.event_code
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists",
        )

    if event_data.event_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Event date must be in the future",
        )

    new_event = Event(
        title=event_data.title,
        description=event_data.description,
        event_code=event_data.event_code,
        location=event_data.location,
        event_date=event_data.event_date,
        price=event_data.price,
        total_seats=event_data.total_seats,
        available_seats=event_data.total_seats,
        created_by=admin.id,
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return event_to_dict(new_event)


# Get all upcoming events
@router.get("/")
def list_upcoming_events(
    db: Session = Depends(get_db),
):
    events = db.query(Event).filter(
        Event.event_date > datetime.now(timezone.utc)
    ).order_by(Event.event_date.asc()).all()

    return [event_to_dict(event) for event in events]


# Search upcoming events
@router.get("/search")
def search_events(
    q: str,
    db: Session = Depends(get_db),
):
    search_term = f"%{q}%"

    events = db.query(Event).filter(
        Event.event_date > datetime.now(timezone.utc),
        or_(
            Event.title.ilike(search_term),
            Event.description.ilike(search_term),
            Event.location.ilike(search_term),
            Event.event_code.ilike(search_term),
        )
    ).order_by(Event.event_date.asc()).all()

    return [event_to_dict(event) for event in events]
