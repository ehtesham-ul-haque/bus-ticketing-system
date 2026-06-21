from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.database import get_db
from app.models.booking import Booking
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.ticket import TicketResponse

router = APIRouter(
    prefix="/api/tickets",
    tags=["Tickets"]
)


def _generate_ticket_number(booking_id: int) -> str:
    return f"TKT-{booking_id:06d}"


def _check_access(booking: Booking, current_user: User):
    if current_user.role == "customer" and booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to access this ticket")


@router.post("/generate/{booking_id}", response_model=TicketResponse)
def generate_ticket(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generates (or returns the existing) ticket for a booking."""

    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    _check_access(booking, current_user)

    if booking.booking_status == "Cancelled":
        raise HTTPException(status_code=400, detail="Cannot generate a ticket for a cancelled booking")

    if booking.ticket:
        return booking.ticket

    ticket = Ticket(
        booking_id=booking.id,
        ticket_number=_generate_ticket_number(booking.id),
        passenger_name=current_user.full_name,
        seat_number=booking.seat_number,
        status="Active",
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    return ticket


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    _check_access(ticket.booking, current_user)

    return ticket


@router.get("/booking/{booking_id}", response_model=TicketResponse)
def get_ticket_by_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    _check_access(booking, current_user)

    if not booking.ticket:
        raise HTTPException(status_code=404, detail="Ticket has not been generated for this booking")

    return booking.ticket
