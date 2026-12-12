
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Booking, Event, User
from app.schemas import BookingCreate
from app.dependencies import get_current_user


# Router for booking tickets
router = APIRouter(prefix="/api/events", tags=["Bookings"])

# Router for viewing personal bookings
my_bookings_router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"],
)


@router.post("/{event_id}/book", status_code=status.HTTP_201_CREATED)
def book_tickets(
    event_id: int,
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Find the event
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    # Handle SQLite timezone-naive datetime
    event_date = event.event_date

    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    # Prevent booking past events
    if event_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot book tickets for past events",
        )

    # Check available seats
    if booking_data.tickets > event.available_seats:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough seats available",
        )

    # Calculate total price
    total_price = event.price * booking_data.tickets

    # Create booking
    new_booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        tickets=booking_data.tickets,
        total_price=total_price,
        status="confirmed",
    )

    # Reduce available seats
    event.available_seats -= booking_data.tickets

    # Save changes
    try:
        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Booking failed",
        )

    # Return booking details
    return {
        "id": new_booking.id,
        "user_id": new_booking.user_id,
        "event_id": new_booking.event_id,
        "tickets": new_booking.tickets,
        "total_price": new_booking.total_price,
        "booking_date": new_booking.booking_date,
        "status": new_booking.status,
    }


# Get bookings of the currently logged-in user
@my_bookings_router.get("/me")
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Get bookings belonging only to the current user
    results = (
        db.query(Booking, Event)
        .join(Event, Booking.event_id == Event.id)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.booking_date.desc())
        .all()
    )

    # Return booking details along with event information
    return [
        {
            "id": booking.id,
            "user_id": booking.user_id,
            "event_id": booking.event_id,
            "event_title": event.title,
            "event_code": event.event_code,
            "location": event.location,
            "event_date": event.event_date,
            "tickets": booking.tickets,
            "total_price": booking.total_price,
            "booking_date": booking.booking_date,
            "status": booking.status,
        }
        for booking, event in results
    ]


@my_bookings_router.post("/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Find the booking
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )

    # Check whether the logged-in user owns this booking
    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot cancel another user's booking",
        )

    # Prevent cancelling an already cancelled booking
    if booking.status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking is already cancelled",
        )

    # Find the associated event
    event = db.query(Event).filter(
        Event.id == booking.event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    # Handle SQLite timezone-naive datetime
    event_date = event.event_date

    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    # Cancellation is allowed only before the event starts
    if event_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel booking after the event starts",
        )

    # Restore the available seats and update booking status
    try:
        event.available_seats += booking.tickets
        booking.status = "cancelled"

        db.commit()
        db.refresh(booking)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Booking cancellation failed",
        )

    return {
        "message": "Booking cancelled successfully",
        "id": booking.id,
        "status": booking.status,
        "restored_seats": booking.tickets,
    }
