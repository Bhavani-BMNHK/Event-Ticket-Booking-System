
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Event, User
from app.schemas import EventCreate,EventUpdate, AddSeatsRequest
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


# Update an existing event (Admin only)
@router.put("/{event_id}")
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    update_data = event_data.model_dump(exclude_unset=True)

    if "event_date" in update_data:
        if update_data["event_date"] <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=400,
                detail="Event date must be in the future",
            )

    if "total_seats" in update_data:
        new_total = update_data["total_seats"]

        booked_seats = event.total_seats - event.available_seats

        if new_total < booked_seats:
            raise HTTPException(
                status_code=400,
                detail="Total seats cannot be less than booked seats",
            )

        event.total_seats = new_total
        event.available_seats = new_total - booked_seats

    for field, value in update_data.items():
        if field != "total_seats":
            setattr(event, field, value)

    db.commit()
    db.refresh(event)

    return event_to_dict(event)


# Delete an existing event (Admin only)
@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    db.delete(event)
    db.commit()

    return {
        "message": "Event deleted successfully"
    }


# Add more seats to an event (Admin only)
@router.post("/{event_id}/add-seats")
def add_event_seats(
    event_id: int,
    seat_data: AddSeatsRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found",
        )

    event.total_seats += seat_data.seats
    event.available_seats += seat_data.seats

    db.commit()
    db.refresh(event)

    return event_to_dict(event)
