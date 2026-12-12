
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Event, User
from app.schemas import EventCreate
from app.dependencies import get_admin_user


router = APIRouter(prefix="/api/events", tags=["Events"])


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

    return {
        "id": new_event.id,
        "title": new_event.title,
        "description": new_event.description,
        "event_code": new_event.event_code,
        "location": new_event.location,
        "event_date": new_event.event_date,
        "price": new_event.price,
        "total_seats": new_event.total_seats,
        "available_seats": new_event.available_seats,
        "created_by": new_event.created_by,
    }
