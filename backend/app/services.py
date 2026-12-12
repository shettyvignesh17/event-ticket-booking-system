"""Business rules. Seat and status changes are atomic so requests cannot oversell."""
from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .models import Booking, Event, User, utcnow


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(404, "Event not found")
    return event


def save_event(db: Session, event: Event, data: dict) -> Event:
    for key, value in data.items():
        setattr(event, key, value)
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, f"Event code {data['code']} already exists")
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = get_event(db, event_id)
    if db.scalar(select(Booking.id).where(Booking.event_id == event_id).limit(1)):
        raise HTTPException(409, "Cannot delete an event that has booking records")
    db.delete(event)
    db.commit()


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    event = get_event(db, event_id)
    db.execute(update(Event).where(Event.id == event_id).values(seats=Event.seats + seats))
    db.commit()
    return event


def book(db: Session, user: User, event_id: int, tickets: int) -> Booking:
    event = get_event(db, event_id)
    if event.starts_at <= utcnow():
        raise HTTPException(400, "This event has already started")
    reserved = db.execute(update(Event)
                          .where(Event.id == event_id, Event.seats >= tickets)
                          .values(seats=Event.seats - tickets))
    if reserved.rowcount == 0:
        db.rollback()
        raise HTTPException(400, "Not enough seats available")
    booking = Booking(user_id=user.id, event_id=event_id, tickets=tickets,
                      total_paise=event.price_paise * tickets)
    db.add(booking)
    db.commit()
    return booking


def cancel(db: Session, user: User, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(404, "Booking not found")
    if booking.user_id != user.id:
        raise HTTPException(403, "You can only cancel your own booking")
    if booking.event.starts_at <= utcnow():
        raise HTTPException(400, "The event has already started")
    changed = db.execute(update(Booking)
                         .where(Booking.id == booking_id, Booking.status == "confirmed")
                         .values(status="cancelled"))
    if changed.rowcount == 0:
        db.rollback()
        raise HTTPException(400, "Booking is already cancelled")
    db.execute(update(Event).where(Event.id == booking.event_id)
               .values(seats=Event.seats + booking.tickets))
    db.commit()
    return booking
