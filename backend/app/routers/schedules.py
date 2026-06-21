from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin_or_staff
from app.database.database import get_db
from app.models.bus import Bus
from app.models.route import Route
from app.models.schedule import Schedule
from app.schemas.schedule import (
    ScheduleCreate,
    ScheduleDetailResponse,
    ScheduleResponse,
    ScheduleUpdate,
)

router = APIRouter(
    prefix="/api/schedules",
    tags=["Schedules"]
)


def _to_detail(schedule: Schedule) -> ScheduleDetailResponse:
    return ScheduleDetailResponse(
        id=schedule.id,
        bus_id=schedule.bus_id,
        route_id=schedule.route_id,
        departure_time=schedule.departure_time,
        arrival_time=schedule.arrival_time,
        available_seats=schedule.available_seats,
        bus_name=schedule.bus.bus_name if schedule.bus else None,
        bus_type=schedule.bus.bus_type if schedule.bus else None,
        source=schedule.route.source if schedule.route else None,
        destination=schedule.route.destination if schedule.route else None,
    )


@router.post("/", response_model=ScheduleResponse)
def create_schedule(
    schedule: ScheduleCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    bus = db.query(Bus).filter(Bus.id == schedule.bus_id).first()
    if not bus:
        raise HTTPException(status_code=404, detail="Bus not found")

    route = db.query(Route).filter(Route.id == schedule.route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")

    new_schedule = Schedule(
        bus_id=schedule.bus_id,
        route_id=schedule.route_id,
        departure_time=schedule.departure_time,
        arrival_time=schedule.arrival_time,
        available_seats=schedule.available_seats
    )

    db.add(new_schedule)
    db.commit()
    db.refresh(new_schedule)

    return new_schedule


@router.get("/", response_model=list[ScheduleDetailResponse])
def get_schedules(db: Session = Depends(get_db)):
    schedules = db.query(Schedule).all()
    return [_to_detail(s) for s in schedules]


@router.get("/search", response_model=list[ScheduleDetailResponse])
def search_schedules(
    source: str | None = None,
    destination: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Schedule).join(Route)

    if source:
        query = query.filter(Route.source.ilike(f"%{source}%"))

    if destination:
        query = query.filter(Route.destination.ilike(f"%{destination}%"))

    return [_to_detail(s) for s in query.all()]


@router.get("/{schedule_id}", response_model=ScheduleDetailResponse)
def get_schedule(schedule_id: int, db: Session = Depends(get_db)):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return _to_detail(schedule)


@router.get("/{schedule_id}/available-seats")
def get_available_seats(schedule_id: int, db: Session = Depends(get_db)):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    booked_seats = [
        b.seat_number
        for b in schedule.bookings
        if b.booking_status != "Cancelled"
    ]

    return {
        "schedule_id": schedule.id,
        "total_seats": schedule.bus.total_seats if schedule.bus else None,
        "available_seats": schedule.available_seats,
        "booked_seat_numbers": booked_seats,
    }


@router.put("/{schedule_id}", response_model=ScheduleResponse)
def update_schedule(
    schedule_id: int,
    schedule_update: ScheduleUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    for field, value in schedule_update.dict(exclude_unset=True).items():
        setattr(schedule, field, value)

    db.commit()
    db.refresh(schedule)

    return schedule


@router.delete("/{schedule_id}")
def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    db.delete(schedule)
    db.commit()

    return {"message": "Schedule deleted successfully"}
