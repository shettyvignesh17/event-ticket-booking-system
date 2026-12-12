"""HTTP layer only: parse the request, call a service, shape the reply."""
from datetime import timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from . import services
from .database import get_db
from .models import Booking, Event, User, utcnow
from .schemas import BookingIn, Credentials, EventIn, SeatsIn, event_out, iso
from .security import (admin_user, create_token, current_user, hash_password,
                       verify_password)

router = APIRouter(prefix="/api")


def session_out(user: User) -> dict:
    return {"token": create_token(user), "email": user.email, "is_admin": user.is_admin}


@router.post("/auth/register", status_code=201)
def register(body: Credentials, db: Session = Depends(get_db)):
    user = User(email=body.email.lower(), password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Email is already registered")
    return session_out(user)


@router.post("/auth/login")
def login(body: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return session_out(user)


def upcoming():
    return select(Event).where(Event.starts_at > utcnow()).order_by(Event.starts_at)


@router.get("/events", dependencies=[Depends(current_user)])
def list_events(db: Session = Depends(get_db)):
    return [event_out(e) for e in db.scalars(upcoming())]


def naive(value):
    return value.astimezone(timezone.utc).replace(tzinfo=None)


@router.get("/events/search", dependencies=[Depends(current_user)])
def search_events(name: str | None = None, venue: str | None = None,
                  category: str | None = None,
                  date_from: AwareDatetime | None = None,
                  date_to: AwareDatetime | None = None,
                  min_price: float | None = None, max_price: float | None = None,
                  db: Session = Depends(get_db)):
    filters = []
    if name:
        filters.append(Event.name.icontains(name, autoescape=True))
    if venue:
        filters.append(Event.venue.icontains(venue, autoescape=True))
    if category:
        filters.append(Event.category.icontains(category, autoescape=True))
    if date_from:
        filters.append(Event.starts_at >= naive(date_from))
    if date_to:
        filters.append(Event.starts_at <= naive(date_to))
    if min_price is not None:
        filters.append(Event.price_paise >= min_price * 100)
    if max_price is not None:
        filters.append(Event.price_paise <= max_price * 100)
    return [event_out(e) for e in db.scalars(upcoming().where(*filters))]


@router.post("/events", status_code=201, dependencies=[Depends(admin_user)])
def create_event(body: EventIn, db: Session = Depends(get_db)):
    return event_out(services.save_event(db, Event(), body.columns()))


@router.put("/events/{event_id}", dependencies=[Depends(admin_user)])
def update_event(event_id: int, body: EventIn, db: Session = Depends(get_db)):
    event = services.get_event(db, event_id)
    return event_out(services.save_event(db, event, body.columns()))


@router.delete("/events/{event_id}", status_code=204, dependencies=[Depends(admin_user)])
def remove_event(event_id: int, db: Session = Depends(get_db)):
    services.delete_event(db, event_id)


@router.post("/events/{event_id}/add-seats", dependencies=[Depends(admin_user)])
def add_seats(event_id: int, body: SeatsIn, db: Session = Depends(get_db)):
    return event_out(services.add_seats(db, event_id, body.seats))


def booking_out(b: Booking) -> dict:
    return {"id": b.id, "event_id": b.event_id, "event_name": b.event.name,
            "venue": b.event.venue, "starts_at": iso(b.event.starts_at),
            "tickets": b.tickets, "total_price": b.total_paise / 100,
            "booked_at": iso(b.booked_at), "status": b.status,
            "can_cancel": b.status == "confirmed" and b.event.starts_at > utcnow()}


@router.post("/events/{event_id}/book", status_code=201)
def book(event_id: int, body: BookingIn, user: User = Depends(current_user),
         db: Session = Depends(get_db)):
    return booking_out(services.book(db, user, event_id, body.tickets))


@router.get("/bookings/me")
def my_bookings(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.id.desc())
    return [booking_out(b) for b in db.scalars(query)]


@router.post("/bookings/{booking_id}/cancel")
def cancel(booking_id: int, user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    return booking_out(services.cancel(db, user, booking_id))
