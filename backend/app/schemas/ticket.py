from datetime import datetime

from pydantic import BaseModel


class TicketResponse(BaseModel):
    id: int
    booking_id: int
    ticket_number: str
    passenger_name: str
    seat_number: str
    status: str
    issued_at: datetime | None = None

    class Config:
        from_attributes = True
