from datetime import datetime

from pydantic import BaseModel


class BookingCreate(BaseModel):
    schedule_id: int
    seat_number: str
    passenger_name: str | None = None


class BookingResponse(BaseModel):
    id: int
    user_id: int
    schedule_id: int
    seat_number: str
    booking_status: str
    booking_date: datetime | None = None

    class Config:
        from_attributes = True


class BookingCancel(BaseModel):
    reason: str | None = None
