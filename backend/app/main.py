from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.database import Base, engine

from app.models.user import User
from app.models.bus import Bus
from app.models.route import Route
from app.models.schedule import Schedule
from app.models.booking import Booking
from app.models.payment import Payment
from app.models.ticket import Ticket

from app.routers.auth import router as auth_router
from app.routers.buses import router as bus_router
from app.routers.routes import router as route_router
from app.routers.schedules import router as schedule_router
from app.routers.bookings import router as booking_router
from app.routers.payments import router as payment_router
from app.routers.tickets import router as ticket_router
from app.routers.reports import router as report_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Bus Ticketing Management System",
    description="API for ICT BD Bus Services Ltd. online bus ticketing platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(bus_router)
app.include_router(route_router)
app.include_router(schedule_router)
app.include_router(booking_router)
app.include_router(payment_router)
app.include_router(ticket_router)
app.include_router(report_router)


@app.get("/")
def root():
    return {"message": "Bus Ticketing API Running"}
