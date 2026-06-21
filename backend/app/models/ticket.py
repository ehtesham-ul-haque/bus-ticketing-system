from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    booking_id = Column(
        Integer,
        ForeignKey("bookings.id"),
        nullable=False,
        unique=True
    )

    ticket_number = Column(
        String(50),
        unique=True,
        nullable=False
    )

    passenger_name = Column(
        String(100),
        nullable=False
    )

    seat_number = Column(
        String(20),
        nullable=False
    )

    status = Column(
        String(20),
        default="Active"
    )

    issued_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    booking = relationship("Booking", back_populates="ticket")