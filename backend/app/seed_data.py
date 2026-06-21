"""
Seed script for testing requirements (Task 5):
- 1 Admin account (for bootstrapping role-protected endpoints)
- 5 sample buses
- 5 sample routes
- 5 schedules (one per bus/route pair)
- 5 customers
- 10 bookings (with auto-generated tickets)
- 2 of those bookings cancelled

Run with:
    cd backend
    python -m app.seed_data
"""

from app.database.database import Base, SessionLocal, engine
from app.core.security import hash_password

from app.models.user import User
from app.models.bus import Bus
from app.models.route import Route
from app.models.schedule import Schedule
from app.models.booking import Booking
from app.models.ticket import Ticket
from app.models.payment import Payment

Base.metadata.create_all(bind=engine)

db = SessionLocal()


def get_or_create_admin():
    admin = db.query(User).filter(User.email == "admin@busticketing.com").first()
    if admin:
        return admin

    admin = User(
        full_name="System Administrator",
        email="admin@busticketing.com",
        phone="01700000000",
        password_hash=hash_password("Admin@123"),
        role="admin",
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    print(f"Created admin: {admin.email} / password: Admin@123")
    return admin


def create_buses():
    bus_data = [
        ("Green Line Express", "GL-1001", 40, "AC", "https://via.placeholder.com/300x200?text=Green+Line+Express"),
        ("Shohagh Paribahan", "SP-2002", 36, "AC", "https://via.placeholder.com/300x200?text=Shohagh+Paribahan"),
        ("Hanif Enterprise", "HE-3003", 44, "Non-AC", "https://via.placeholder.com/300x200?text=Hanif+Enterprise"),
        ("Ena Transport", "ET-4004", 40, "Non-AC", "https://via.placeholder.com/300x200?text=Ena+Transport"),
        ("Desh Travels", "DT-5005", 32, "AC", "https://via.placeholder.com/300x200?text=Desh+Travels"),
    ]

    buses = []
    for name, number, seats, bus_type, image_url in bus_data:
        bus = db.query(Bus).filter(Bus.bus_number == number).first()
        if not bus:
            bus = Bus(bus_name=name, bus_number=number, total_seats=seats, bus_type=bus_type, image_url=image_url)
            db.add(bus)
            db.commit()
            db.refresh(bus)
        buses.append(bus)

    print(f"Buses ready: {len(buses)}")
    return buses


def create_routes():
    route_data = [
        ("Dhaka", "Chattogram", 264),
        ("Dhaka", "Sylhet", 247),
        ("Dhaka", "Cox's Bazar", 414),
        ("Dhaka", "Rajshahi", 256),
        ("Dhaka", "Khulna", 334),
    ]

    routes = []
    for source, destination, distance in route_data:
        route = db.query(Route).filter(
            Route.source == source, Route.destination == destination
        ).first()
        if not route:
            route = Route(source=source, destination=destination, distance_km=distance)
            db.add(route)
            db.commit()
            db.refresh(route)
        routes.append(route)

    print(f"Routes ready: {len(routes)}")
    return routes


def create_schedules(buses, routes):
    departure_times = [
        "2026-06-25 08:00", "2026-06-25 09:30", "2026-06-25 14:00",
        "2026-06-26 07:00", "2026-06-26 22:00",
    ]
    arrival_times = [
        "2026-06-25 14:00", "2026-06-25 15:30", "2026-06-25 20:00",
        "2026-06-26 13:30", "2026-06-27 04:30",
    ]

    schedules = []
    for bus, route, dep, arr in zip(buses, routes, departure_times, arrival_times):
        existing = db.query(Schedule).filter(
            Schedule.bus_id == bus.id, Schedule.route_id == route.id
        ).first()
        if existing:
            schedules.append(existing)
            continue
        schedule = Schedule(
            bus_id=bus.id,
            route_id=route.id,
            departure_time=dep,
            arrival_time=arr,
            available_seats=bus.total_seats,
        )
        db.add(schedule)
        db.commit()
        db.refresh(schedule)
        schedules.append(schedule)

    print(f"Schedules ready: {len(schedules)}")
    return schedules


def create_customers():
    customer_data = [
        ("Rahim Uddin", "rahim@example.com", "01711111111"),
        ("Karim Hossain", "karim@example.com", "01722222222"),
        ("Fatema Begum", "fatema@example.com", "01733333333"),
        ("Sultana Akter", "sultana@example.com", "01744444444"),
        ("Jahidul Islam", "jahidul@example.com", "01755555555"),
    ]

    customers = []
    for name, email, phone in customer_data:
        customer = db.query(User).filter(User.email == email).first()
        if not customer:
            customer = User(
                full_name=name,
                email=email,
                phone=phone,
                password_hash=hash_password("Customer@123"),
                role="customer",
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
        customers.append(customer)

    print(f"Customers ready: {len(customers)} (password for all: Customer@123)")
    return customers


def create_bookings(customers, schedules):
    if db.query(Booking).count() >= 10:
        print("Bookings already seeded, skipping.")
        return

    seat_counter = 1
    bookings = []

    for i in range(10):
        customer = customers[i % len(customers)]
        schedule = schedules[i % len(schedules)]
        seat_number = f"S{seat_counter}"
        seat_counter += 1

        booking = Booking(
            user_id=customer.id,
            schedule_id=schedule.id,
            seat_number=seat_number,
            booking_status="Booked",
        )
        db.add(booking)
        if schedule.available_seats > 0:
            schedule.available_seats -= 1
        db.commit()
        db.refresh(booking)

        ticket = Ticket(
            booking_id=booking.id,
            ticket_number=f"TKT-{booking.id:06d}",
            passenger_name=customer.full_name,
            seat_number=seat_number,
            status="Active",
        )
        db.add(ticket)

        payment = Payment(
            booking_id=booking.id,
            amount=850.0,
            payment_method="bKash" if i % 2 == 0 else "Card",
            payment_status="Paid",
        )
        db.add(payment)
        db.commit()

        bookings.append(booking)

    # Cancel 2 of the bookings to satisfy the testing requirement.
    for booking in bookings[:2]:
        booking.booking_status = "Cancelled"
        schedule = db.query(Schedule).filter(Schedule.id == booking.schedule_id).first()
        if schedule:
            schedule.available_seats += 1
        if booking.ticket:
            booking.ticket.status = "Cancelled"

    db.commit()
    print(f"Bookings created: {len(bookings)} (2 cancelled)")


def main():
    get_or_create_admin()
    buses = create_buses()
    routes = create_routes()
    schedules = create_schedules(buses, routes)
    customers = create_customers()
    create_bookings(customers, schedules)
    db.close()
    print("\nSeed data created successfully.")


if __name__ == "__main__":
    main()
