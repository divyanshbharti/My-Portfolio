"""Document API authorization and history behavior."""


def register(client, name: str, email: str) -> str:
    response = client.post("/api/auth/register", json={
        "name": name, "email": email, "password": "StrongPassword9", "confirm_password": "StrongPassword9"
    })
    return response.json()["access_token"]


def headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_document_history_and_viewer_permissions(client) -> None:
    owner = register(client, "Owner", "owner@example.com")
    viewer = register(client, "Viewer", "viewer@example.com")
    created = client.post("/api/documents", headers=headers(owner), json={
        "title": "Shared note", "document_type": "note", "content": "first"
    })
    assert created.status_code == 201
    document_id = created.json()["id"]
    shared = client.post(f"/api/documents/{document_id}/collaborators", headers=headers(owner), json={
        "email": "viewer@example.com", "role": "viewer"
    })
    assert shared.status_code == 201
    assert client.put(f"/api/documents/{document_id}", headers=headers(viewer), json={"content": "blocked"}).status_code == 403
    updated = client.put(f"/api/documents/{document_id}", headers=headers(owner), json={"content": "second", "expected_revision": 0})
    assert updated.status_code == 200
    history = client.get(f"/api/documents/{document_id}/versions", headers=headers(viewer))
    assert history.status_code == 200
    assert [item["version_number"] for item in history.json()] == [1, 0]
