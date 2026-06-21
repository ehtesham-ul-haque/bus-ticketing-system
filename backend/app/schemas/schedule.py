from pydantic import BaseModel


class ScheduleCreate(BaseModel):
    bus_id: int
    route_id: int
    departure_time: str
    arrival_time: str
    available_seats: int


class ScheduleUpdate(BaseModel):
    bus_id: int | None = None
    route_id: int | None = None
    departure_time: str | None = None
    arrival_time: str | None = None
    available_seats: int | None = None


class ScheduleResponse(BaseModel):
    id: int
    bus_id: int
    route_id: int
    departure_time: str
    arrival_time: str
    available_seats: int

    class Config:
        from_attributes = True


class ScheduleDetailResponse(ScheduleResponse):
    bus_name: str | None = None
    bus_type: str | None = None
    source: str | None = None
    destination: str | None = None
