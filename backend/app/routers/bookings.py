from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_admin_or_staff
from app.database.database import get_db
from app.models.booking import Booking
from app.models.schedule import Schedule
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.booking import BookingCancel, BookingCreate, BookingResponse

router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"]
)


def _generate_ticket_number(booking_id: int) -> str:
    return f"TKT-{booking_id:06d}"


@router.post("/", response_model=BookingResponse)
def create_booking(
    booking: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    schedule = db.query(Schedule).filter(Schedule.id == booking.schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    if schedule.available_seats <= 0:
        raise HTTPException(status_code=400, detail="No seats available on this schedule")

    seat_taken = db.query(Booking).filter(
        Booking.schedule_id == booking.schedule_id,
        Booking.seat_number == booking.seat_number,
        Booking.booking_status != "Cancelled",
    ).first()

    if seat_taken:
        raise HTTPException(status_code=400, detail="Seat already booked for this schedule")

    new_booking = Booking(
        user_id=current_user.id,
        schedule_id=booking.schedule_id,
        seat_number=booking.seat_number,
    )

    schedule.available_seats -= 1

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    # Auto-generate the ticket for the new booking.
    ticket = Ticket(
        booking_id=new_booking.id,
        ticket_number=_generate_ticket_number(new_booking.id),
        passenger_name=booking.passenger_name or current_user.full_name,
        seat_number=new_booking.seat_number,
        status="Active",
    )
    db.add(ticket)
    db.commit()

    return new_booking


@router.get("/", response_model=list[BookingResponse])
def get_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff),
):
    """Admin/staff view of all bookings."""
    return db.query(Booking).all()


@router.get("/history", response_model=list[BookingResponse])
def get_my_booking_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Logged-in customer's own booking history."""
    return (
        db.query(Booking)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.booking_date.desc())
        .all()
    )


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if current_user.role == "customer" and booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to view this booking")

    return booking


@router.patch("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    cancel_data: BookingCancel | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if current_user.role == "customer" and booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to cancel this booking")

    if booking.booking_status == "Cancelled":
        raise HTTPException(status_code=400, detail="Booking is already cancelled")

    booking.booking_status = "Cancelled"

    schedule = db.query(Schedule).filter(Schedule.id == booking.schedule_id).first()
    if schedule:
        schedule.available_seats += 1

    if booking.ticket:
        booking.ticket.status = "Cancelled"

    db.commit()
    db.refresh(booking)

    return booking
