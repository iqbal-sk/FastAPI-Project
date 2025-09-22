import datetime as dt
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def register_and_login(email: str, password: str) -> str:
    client.post("/auth/register", json={"email": email, "password": password})
    r = client.post("/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200
    return r.json()["access_token"]


def test_create_requires_auth():
    r = client.post(
        "/expenses",
        json={
            "amount": 10,
            "currency": "USD",
            "category": "FOOD",
            "spent_at": dt.datetime.utcnow().isoformat(),
        },
    )
    assert r.status_code in (401, 403)


def test_crud_and_filters():
    token = register_and_login("alice@example.com", "secret123")
    headers = {"Authorization": f"Bearer {token}"}

    base = {
        "amount": 25.5,
        "currency": "USD",
        "category": "FOOD",
        "note": "Lunch",
        "spent_at": dt.datetime(2025, 1, 15, 12, 0, 0).isoformat(),
    }

    # Create
    r = client.post("/expenses", json=base, headers=headers)
    assert r.status_code == 201
    exp = r.json()
    exp_id = exp.get("id")
    assert exp_id is not None

    # Get one
    r = client.get(f"/expenses/{exp_id}", headers=headers)
    assert r.status_code == 200
    assert r.json()["id"] == exp_id

    # List with filters
    r = client.get(
        "/expenses",
        params={
            "category": "FOOD",
            "min": 10,
            "max": 30,
            "start": "2025-01-01",
            "end": "2025-01-31",
            "limit": 50,
            "offset": 0,
        },
        headers=headers,
    )
    assert r.status_code == 200
    items = r.json()
    assert isinstance(items, list) and len(items) >= 1

    # Update (PUT)
    upd = dict(base)
    upd["note"] = "Lunch w/ team"
    r = client.put(f"/expenses/{exp_id}", json=upd, headers=headers)
    assert r.status_code == 200
    assert r.json()["note"].startswith("Lunch")

    # Patch
    r = client.patch(f"/expenses/{exp_id}", json={"note": "Team lunch"}, headers=headers)
    assert r.status_code == 200
    assert r.json()["note"] == "Team lunch"

    # Analytics summary
    r = client.get(
        "/analytics/summary",
        params={"start": "2025-01-01", "end": "2025-01-31"},
        headers=headers,
    )
    assert r.status_code == 200
    summary = r.json()
    assert isinstance(summary, dict) and "FOOD" in summary

    # Delete
    r = client.delete(f"/expenses/{exp_id}", headers=headers)
    assert r.status_code == 204

    # Get after delete -> 404
    r = client.get(f"/expenses/{exp_id}", headers=headers)
    assert r.status_code == 404


def test_validation_rules():
    token = register_and_login("bob@example.com", "secret123")
    headers = {"Authorization": f"Bearer {token}"}
    bad = {
        "amount": -1,
        "currency": "USD",
        "category": "FOOD",
        "spent_at": dt.datetime.utcnow().isoformat(),
    }
    r = client.post("/expenses", json=bad, headers=headers)
    assert r.status_code in (400, 422)

