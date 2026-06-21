from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin_or_staff
from app.database.database import get_db
from app.models.route import Route
from app.schemas.route import RouteCreate, RouteResponse, RouteUpdate

router = APIRouter(
    prefix="/api/routes",
    tags=["Routes"]
)


@router.post("/", response_model=RouteResponse)
def create_route(
    route: RouteCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    new_route = Route(
        source=route.source,
        destination=route.destination,
        distance_km=route.distance_km
    )

    db.add(new_route)
    db.commit()
    db.refresh(new_route)

    return new_route


@router.get("/", response_model=list[RouteResponse])
def get_routes(db: Session = Depends(get_db)):
    return db.query(Route).all()


@router.get("/search", response_model=list[RouteResponse])
def search_routes(
    source: str | None = None,
    destination: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Route)

    if source:
        query = query.filter(Route.source.ilike(f"%{source}%"))

    if destination:
        query = query.filter(Route.destination.ilike(f"%{destination}%"))

    return query.all()


@router.get("/{route_id}", response_model=RouteResponse)
def get_route(route_id: int, db: Session = Depends(get_db)):
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route


@router.put("/{route_id}", response_model=RouteResponse)
def update_route(
    route_id: int,
    route_update: RouteUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")

    for field, value in route_update.dict(exclude_unset=True).items():
        setattr(route, field, value)

    db.commit()
    db.refresh(route)

    return route


@router.delete("/{route_id}")
def delete_route(
    route_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")

    db.delete(route)
    db.commit()

    return {"message": "Route deleted successfully"}
