import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_register_success():
    payload = {"email": "student@example.com", "password": "secret123"}
    r = client.post("/auth/register", json=payload)
    assert r.status_code in (200, 201)
    data = r.json()
    assert "id" in data and "email" in data
    assert data["email"] == payload["email"]


def test_login_success():
    # ensure user exists
    payload = {"email": "login@example.com", "password": "secret123"}
    client.post("/auth/register", json=payload)

    r = client.post("/auth/login", data={"username": payload["email"], "password": payload["password"]})
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body and isinstance(body["access_token"], str)
    assert body.get("token_type", "bearer").lower() == "bearer"

