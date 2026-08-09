"""Authentication endpoint behavior."""

def registration_payload() -> dict[str, str]:
    return {"name": "Asha Patel", "email": "asha@example.com", "password": "StrongPassword9", "confirm_password": "StrongPassword9"}


def test_register_then_read_profile(client) -> None:
    response = client.post("/api/auth/register", json=registration_payload())
    assert response.status_code == 201
    token = response.json()["access_token"]
    profile = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert profile.status_code == 200
    assert profile.json() == {"id": 1, "name": "Asha Patel", "email": "asha@example.com"}


def test_login_rejects_wrong_password(client) -> None:
    client.post("/api/auth/register", json=registration_payload())
    assert client.post("/api/auth/login", json={"email": "asha@example.com", "password": "wrong"}).status_code == 401


def test_duplicate_email_is_rejected(client) -> None:
    client.post("/api/auth/register", json=registration_payload())
    assert client.post("/api/auth/register", json=registration_payload()).status_code == 409
