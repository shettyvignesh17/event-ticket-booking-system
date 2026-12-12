import pytest
from .conftest import event_data


def test_only_admin_can_manage_events(client, user, event):
    url = f"/api/events/{event['id']}"
    assert client.post("/api/events", json=event_data("X"), headers=user).status_code == 403
    assert client.put(url, json=event_data(), headers=user).status_code == 403
    assert client.delete(url, headers=user).status_code == 403
    assert client.post(url + "/add-seats", json={"seats": 1}, headers=user).status_code == 403


def test_duplicate_code_rejected_on_add_and_update(client, admin, event):
    again = client.post("/api/events", json=event_data("evt1"), headers=admin)
    assert again.status_code == 409 and "already exists" in again.json()["detail"]
    other = client.post("/api/events", json=event_data("EVT2"), headers=admin).json()
    clash = client.put(f"/api/events/{other['id']}", json=event_data("EVT1"), headers=admin)
    assert clash.status_code == 409


def test_list_shows_only_upcoming(client, admin, event):
    client.post("/api/events", json=event_data("OLD", days=-1), headers=admin)
    assert [e["code"] for e in client.get("/api/events", headers=admin).json()] == ["EVT1"]


@pytest.mark.parametrize("query,found", [
    ({"name": "rock"}, 1), ({"venue": "palace"}, 1), ({"category": "sports"}, 0),
    ({"min_price": 400, "max_price": 600}, 1), ({"max_price": 100}, 0),
    ({"date_from": "2000-01-01T00:00:00Z"}, 1), ({"date_to": "2000-01-01T00:00:00Z"}, 0),
])
def test_search(client, user, event, query, found):
    result = client.get("/api/events/search", params=query, headers=user)
    assert len(result.json()) == found


def test_update_add_seats_and_delete(client, admin, event):
    url = f"/api/events/{event['id']}"
    changed = client.put(url, json=event_data(name="Jazz Night"), headers=admin)
    assert changed.json()["name"] == "Jazz Night"
    more = client.post(url + "/add-seats", json={"seats": 50}, headers=admin)
    assert more.json()["seats"] == 60
    assert client.delete(url, headers=admin).status_code == 204
    assert client.delete(url, headers=admin).status_code == 404
