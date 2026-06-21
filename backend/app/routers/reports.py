from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin_or_staff
from app.database.database import get_db
from app.models.booking import Booking
from app.models.payment import Payment

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)


@router.get("/daily-bookings")
def daily_booking_report(
    report_date: date = Query(default_factory=date.today),
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    bookings = (
        db.query(Booking)
        .filter(func.date(Booking.booking_date) == report_date)
        .all()
    )

    total_bookings = len(bookings)
    cancelled = len([b for b in bookings if b.booking_status == "Cancelled"])
    confirmed = total_bookings - cancelled

    return {
        "report_date": str(report_date),
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed,
        "cancelled_bookings": cancelled,
        "bookings": [
            {
                "id": b.id,
                "user_id": b.user_id,
                "schedule_id": b.schedule_id,
                "seat_number": b.seat_number,
                "status": b.booking_status,
            }
            for b in bookings
        ],
    }


@router.get("/monthly-sales")
def monthly_sales_report(
    year: int = Query(default_factory=lambda: date.today().year),
    month: int = Query(default_factory=lambda: date.today().month),
    db: Session = Depends(get_db),
    current_user=Depends(require_admin_or_staff),
):
    payments = (
        db.query(Payment)
        .filter(
            func.extract("year", Payment.payment_date) == year,
            func.extract("month", Payment.payment_date) == month,
            Payment.payment_status == "Paid",
        )
        .all()
    )

    total_sales = sum(p.amount for p in payments)
    total_transactions = len(payments)

    daily_breakdown: dict[str, float] = {}
    for p in payments:
        day_key = p.payment_date.date().isoformat() if p.payment_date else "unknown"
        daily_breakdown[day_key] = daily_breakdown.get(day_key, 0) + p.amount

    return {
        "year": year,
        "month": month,
        "total_sales": total_sales,
        "total_transactions": total_transactions,
        "daily_breakdown": daily_breakdown,
    }
