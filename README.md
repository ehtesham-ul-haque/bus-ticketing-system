# Bus Ticketing Management System

ICT BD Bus Services Ltd. — Web-Based Bus Ticketing Management System
Built for: AI Based Professional Software Engineering, Mid-Term Project (Batch 26/5)

## Tech stack

- **Backend:** FastAPI, SQLAlchemy, Pydantic, Uvicorn, python-jose (JWT), passlib (bcrypt)
- **Database:** PostgreSQL 15
- **Frontend:** Plain HTML / CSS / JavaScript (no build step required)

## Project structure

```
bus-ticketing-system/
├── backend/
│   ├── app/
│   │   ├── core/          # security (JWT, hashing) + auth dependencies
│   │   ├── database/      # SQLAlchemy engine/session
│   │   ├── models/        # ORM models (users, buses, routes, schedules, bookings, tickets, payments)
│   │   ├── routers/       # API endpoints
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── seed_data.py   # creates sample/test data (Task 5)
│   │   └── main.py        # FastAPI app entrypoint
│   ├── requirements.txt
│   └── .env
├── frontend/               # static HTML/CSS/JS client (open directly or serve statically)
│   ├── index.html          # Login
│   ├── register.html       # Customer registration
│   ├── dashboard.html      # Dashboard / system overview
│   ├── buses.html          # Bus management (admin/staff)
│   ├── routes.html         # Route management (admin/staff)
│   ├── schedules.html      # Schedule management (admin/staff)
│   ├── schedules-view.html # Search bus, seat selection & booking (customer)
│   ├── payment.html        # Payment + ticket confirmation
│   ├── history.html        # Booking history / cancellation
│   └── reports.html        # Daily & monthly reports (admin/staff)
└── database/
    └── schema.sql           # SQL schema export (for submission / pgAdmin)
```

## Setup

### 1. Database

Create the PostgreSQL database (or let SQLAlchemy create the tables automatically on first run):

```sql
CREATE DATABASE bus_ticketing_db;
```

`backend/database/schema.sql` is also provided as a manual SQL export for the submission requirements.

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Update `backend/.env` if your PostgreSQL credentials differ:

```
DATABASE_URL=postgresql://postgres:postgres123@localhost:5432/bus_ticketing_db
SECRET_KEY=bus-ticketing-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Run the API:

```bash
uvicorn app.main:app --reload
```

The API is now available at `http://127.0.0.1:8000` and Swagger docs at `http://127.0.0.1:8000/docs`.

### 3. Seed sample/test data (Task 5)

```bash
cd backend
python -m app.seed_data
```

This creates:
- 1 admin account: `admin@busticketing.com` / `Admin@123`
- 5 buses, 5 routes, 5 schedules
- 5 customers (password `Customer@123` for all)
- 10 bookings (with tickets + payments), 2 of which are cancelled

### 4. Frontend

The frontend is plain HTML/CSS/JS — no build step. Simplest option:

```bash
cd frontend
python -m http.server 5500
```

Then open `http://127.0.0.1:5500` in a browser. Make sure the backend (step 2) is running on `http://127.0.0.1:8000` — this is configured in `frontend/assets/api.js` via `API_BASE`.

## User roles

| Role     | Can do |
|----------|--------|
| Customer | Register, log in, search buses/routes, select a seat, book & pay for tickets, view/cancel their own bookings & tickets |
| Staff    | Everything a customer can, plus manage buses/routes/schedules, view all bookings/payments, view reports |
| Admin    | Everything staff can, plus create staff/admin accounts (`POST /api/auth/create-staff`) |

> Public registration (`POST /api/auth/register`) always creates a **customer** account. Staff/admin accounts are created by an existing admin (use the seeded admin account above to bootstrap).

## Key API endpoints

| Module | Endpoints |
|---|---|
| Auth | `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`, `POST /api/auth/create-staff` |
| Buses | `GET/POST /api/buses/`, `GET /api/buses/search`, `GET/PUT/DELETE /api/buses/{id}` |
| Routes | `GET/POST /api/routes/`, `GET /api/routes/search`, `GET/PUT/DELETE /api/routes/{id}` |
| Schedules | `GET/POST /api/schedules/`, `GET /api/schedules/search`, `GET /api/schedules/{id}/available-seats`, `GET/PUT/DELETE /api/schedules/{id}` |
| Bookings | `POST /api/bookings/`, `GET /api/bookings/` (admin/staff), `GET /api/bookings/history` (mine), `GET /api/bookings/{id}`, `PATCH /api/bookings/{id}/cancel` |
| Tickets | `POST /api/tickets/generate/{booking_id}`, `GET /api/tickets/{id}`, `GET /api/tickets/booking/{booking_id}` |
| Payments | `POST /api/payments/`, `GET /api/payments/` (admin/staff), `GET /api/payments/history` (mine), `PATCH /api/payments/{id}/status` |
| Reports | `GET /api/reports/daily-bookings?report_date=YYYY-MM-DD`, `GET /api/reports/monthly-sales?year=YYYY&month=MM` |

## Notes for the grader

- Authentication is JWT-based (`python-jose`); passwords are hashed with bcrypt (`passlib`). Logout blacklists the token in-memory for the remainder of its lifetime.
- Booking a seat decrements `Schedule.available_seats`; cancelling a booking restores it and marks the ticket `Cancelled`.
- A ticket is auto-generated on booking, and can also be (re)generated explicitly via `POST /api/tickets/generate/{booking_id}`.
- `app/seed_data.py` satisfies the Task 5 testing requirements (5 buses, 5 routes, 5 customers, 10 bookings, 2 cancellations).
