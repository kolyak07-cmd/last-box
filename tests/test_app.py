
import json

import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture
def client(tmp_path):
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps({"stock": {"A": 5}}),
        encoding="utf-8",
    )
    app = create_app(str(config))
    return TestClient(app)


def test_initial_state(client):
    response = client.get("/state")
    assert response.status_code == 200
    assert response.json() == {
        "available": {"A": 5},
        "active_ids": [],
    }


def test_create_reservation(client):
    response = client.post(
        "/reservations",
        json={"id": "r1", "sku": "A", "quantity": 5},
    )
    assert response.status_code == 201
    assert response.json() == {"id": "r1"}


def test_insufficient_stock(client):
    response = client.post(
        "/reservations",
        json={"id": "r1", "sku": "A", "quantity": 6},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "insufficient_stock"


def test_unknown_sku(client):
    response = client.post(
        "/reservations",
        json={"id": "r1", "sku": "B", "quantity": 1},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "unknown_sku"


def test_invalid_quantity(client):
    response = client.post(
        "/reservations",
        json={"id": "r1", "sku": "A", "quantity": 0},
    )
    assert response.status_code == 422


def test_cancel_reservation(client):
    client.post(
        "/reservations",
        json={"id": "r1", "sku": "A", "quantity": 5},
    )

    response = client.delete("/reservations/r1")
    assert response.status_code == 204

    state = client.get("/state").json()
    assert state == {
        "available": {"A": 5},
        "active_ids": [],
    }


def test_duplicate_id_after_cancel(client):
    client.post(
        "/reservations",
        json={"id": "r1", "sku": "A", "quantity": 1},
    )
    client.delete("/reservations/r1")

    response = client.post(
        "/reservations",
        json={"id": "r1", "sku": "A", "quantity": 1},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "duplicate_id"


def test_cancel_inactive_reservation(client):
    response = client.delete("/reservations/unknown")
    assert response.status_code == 404
    assert response.json()["detail"] == "not_active"
