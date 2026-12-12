BODY = {"email": "a@example.com", "password": "password123"}


def test_register_then_login(client):
    assert client.post("/api/auth/register", json=BODY).status_code == 201
    assert client.post("/api/auth/login", json=BODY).json()["token"]


def test_duplicate_email_rejected(client):
    client.post("/api/auth/register", json=BODY)
    assert client.post("/api/auth/register", json=BODY).status_code == 409


def test_wrong_password_rejected(client):
    client.post("/api/auth/register", json=BODY)
    bad = {**BODY, "password": "wrongpass1"}
    assert client.post("/api/auth/login", json=bad).status_code == 401


def test_protected_routes_need_a_valid_token(client):
    assert client.get("/api/events").status_code == 401
    bad = {"Authorization": "Bearer nonsense"}
    assert client.get("/api/events", headers=bad).status_code == 401
