from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base


class Route(Base):
    __tablename__ = "routes"

    id = Column(Integer, primary_key=True, index=True)

    source = Column(String(100), nullable=False)

    destination = Column(String(100), nullable=False)

    distance_km = Column(Integer, nullable=False)

    schedules = relationship(
        "Schedule",
        back_populates="route"
    )