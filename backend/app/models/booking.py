from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    schedule_id = Column(
        Integer,
        ForeignKey("schedules.id"),
        nullable=False
    )

    seat_number = Column(
        String(20),
        nullable=False
    )

    booking_status = Column(
        String(20),
        default="Booked",
        nullable=False
    )

    booking_date = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    schedule = relationship(
        "Schedule",
        back_populates="bookings"
    )

    payment = relationship(
        "Payment",
        back_populates="booking",
        uselist=False
    )

    ticket = relationship(
        "Ticket",
        back_populates="booking",
        uselist=False
    )