from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database.database import Base


class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)

    bus_id = Column(
        Integer,
        ForeignKey("buses.id"),
        nullable=False
    )

    route_id = Column(
        Integer,
        ForeignKey("routes.id"),
        nullable=False
    )

    departure_time = Column(
        String(50),
        nullable=False
    )

    arrival_time = Column(
        String(50),
        nullable=False
    )

    available_seats = Column(
        Integer,
        nullable=False
    )

    bus = relationship(
        "Bus",
        back_populates="schedules"
    )

    route = relationship(
        "Route",
        back_populates="schedules"
    )

    bookings = relationship(
        "Booking",
        back_populates="schedule"
    )