from pydantic import BaseModel


class RouteCreate(BaseModel):
    source: str
    destination: str
    distance_km: int


class RouteUpdate(BaseModel):
    source: str | None = None
    destination: str | None = None
    distance_km: int | None = None


class RouteResponse(BaseModel):
    id: int
    source: str
    destination: str
    distance_km: int

    class Config:
        from_attributes = True
