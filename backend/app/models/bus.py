from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base


class Bus(Base):
    __tablename__ = "buses"

    id = Column(Integer, primary_key=True, index=True)

    bus_name = Column(String(100), nullable=False)

    bus_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    total_seats = Column(Integer, nullable=False)

    bus_type = Column(String(50), nullable=False)

    image_url = Column(String(500), nullable=True)

    schedules = relationship(
        "Schedule",
        back_populates="bus"
    )