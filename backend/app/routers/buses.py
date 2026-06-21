from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin_or_staff
from app.database.database import get_db
from app.models.bus import Bus
from app.schemas.bus import BusCreate, BusResponse, BusUpdate

router = APIRouter(
    prefix="/api/buses",
    tags=["Buses"]
)


@router.post("/", response_model=BusResponse)
def create_bus(
    bus: BusCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):

    existing_bus = db.query(Bus).filter(
        Bus.bus_number == bus.bus_number
    ).first()

    if existing_bus:
        raise HTTPException(
            status_code=400,
            detail="Bus number already exists"
        )

    new_bus = Bus(
        bus_name=bus.bus_name,
        bus_number=bus.bus_number,
        total_seats=bus.total_seats,
        bus_type=bus.bus_type
    )

    db.add(new_bus)
    db.commit()
    db.refresh(new_bus)

    return new_bus


@router.get("/", response_model=list[BusResponse])
def get_buses(db: Session = Depends(get_db)):
    return db.query(Bus).all()


@router.get("/search", response_model=list[BusResponse])
def search_buses(
    keyword: str | None = None,
    bus_type: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Bus)

    if keyword:
        query = query.filter(
            or_(
                Bus.bus_name.ilike(f"%{keyword}%"),
                Bus.bus_number.ilike(f"%{keyword}%"),
            )
        )

    if bus_type:
        query = query.filter(Bus.bus_type.ilike(f"%{bus_type}%"))

    return query.all()


@router.get("/{bus_id}", response_model=BusResponse)
def get_bus(bus_id: int, db: Session = Depends(get_db)):
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(status_code=404, detail="Bus not found")
    return bus


@router.put("/{bus_id}", response_model=BusResponse)
def update_bus(
    bus_id: int,
    bus_update: BusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(status_code=404, detail="Bus not found")

    update_data = bus_update.dict(exclude_unset=True)

    if "bus_number" in update_data:
        duplicate = db.query(Bus).filter(
            Bus.bus_number == update_data["bus_number"],
            Bus.id != bus_id,
        ).first()
        if duplicate:
            raise HTTPException(status_code=400, detail="Bus number already exists")

    for field, value in update_data.items():
        setattr(bus, field, value)

    db.commit()
    db.refresh(bus)

    return bus


@router.delete("/{bus_id}")
def delete_bus(
    bus_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    bus = db.query(Bus).filter(Bus.id == bus_id).first()
    if not bus:
        raise HTTPException(status_code=404, detail="Bus not found")

    db.delete(bus)
    db.commit()

    return {"message": "Bus deleted successfully"}
