import pytest
from app.database import SessionLocal
from app.models import Event, utcnow
from .conftest import event_data, signup


def book(client, headers, event, tickets=2):
    return client.post(f"/api/events/{event['id']}/book",
                       json={"tickets": tickets}, headers=headers)


def seats(client, headers):
    return client.get("/api/events", headers=headers).json()[0]["seats"]


def start_event(event):
    with SessionLocal() as db:
        db.get(Event, event["id"]).starts_at = utcnow()
        db.commit()


def test_booking_records_price_and_reduces_seats(client, user, event):
    booking = book(client, user, event).json()
    assert booking["total_price"] == 1000 and booking["status"] == "confirmed"
    assert booking["booked_at"]
    assert seats(client, user) == 8


def test_total_keeps_price_at_time_of_booking(client, user, admin, event):
    book(client, user, event)
    client.put(f"/api/events/{event['id']}", json=event_data(price=900), headers=admin)
    assert client.get("/api/bookings/me", headers=user).json()[0]["total_price"] == 1000


@pytest.mark.parametrize("tickets", [0, -1, 1.5, 2.0, "2", True, None, 11])
def test_invalid_ticket_count_leaves_seats_unchanged(client, user, event, tickets):
    assert book(client, user, event, tickets).status_code in (400, 422)
    assert seats(client, user) == 10


def test_started_event_cannot_be_booked_or_cancelled(client, user, event):
    booking = book(client, user, event).json()
    start_event(event)
    assert book(client, user, event).status_code == 400
    url = f"/api/bookings/{booking['id']}/cancel"
    assert client.post(url, headers=user).status_code == 400


def test_cancel_returns_seats_only_once(client, user, event):
    url = f"/api/bookings/{book(client, user, event).json()['id']}/cancel"
    assert client.post(url, headers=user).json()["status"] == "cancelled"
    assert client.post(url, headers=user).status_code == 400
    assert seats(client, user) == 10


def test_only_owner_can_cancel(client, user, event):
    booking = book(client, user, event).json()
    other = signup(client, "other@example.com")
    url = f"/api/bookings/{booking['id']}/cancel"
    assert client.post(url, headers=other).status_code == 403


def test_event_with_bookings_cannot_be_deleted(client, user, admin, event):
    book(client, user, event)
    assert client.delete(f"/api/events/{event['id']}", headers=admin).status_code == 409


def test_missing_records_give_404(client, user):
    assert client.post("/api/events/99/book", json={"tickets": 1}, headers=user).status_code == 404
    assert client.post("/api/bookings/99/cancel", headers=user).status_code == 404
