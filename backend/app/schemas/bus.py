from pydantic import BaseModel


class BusCreate(BaseModel):
    bus_name: str
    bus_number: str
    total_seats: int
    bus_type: str
    image_url: str | None = None


class BusUpdate(BaseModel):
    bus_name: str | None = None
    bus_number: str | None = None
    total_seats: int | None = None
    bus_type: str | None = None
    image_url: str | None = None


class BusResponse(BaseModel):
    id: int
    bus_name: str
    bus_number: str
    total_seats: int
    bus_type: str
    image_url: str | None = None

    class Config:
        from_attributes = True
