from datetime import datetime

from pydantic import BaseModel


class PaymentCreate(BaseModel):
    booking_id: int
    amount: float
    payment_method: str


class PaymentStatusUpdate(BaseModel):
    payment_status: str


class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    amount: float
    payment_method: str
    payment_status: str
    payment_date: datetime | None = None

    class Config:
        from_attributes = True
