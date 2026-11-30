"""Tests for the Flask warehouse user interface."""

import pytest

from app import app, varastot


@pytest.fixture
def client():
    """Provide a test client with an empty in-memory warehouse list."""
    varastot.clear()
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client
    varastot.clear()


def test_user_can_create_multiple_warehouses(client):
    """Warehouse creation adds named warehouses to the front-page list."""
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot", data={"nimi": "Olut", "tilavuus": "20"})

    response = client.get("/")

    assert response.status_code == 200
    assert b"Mehu" in response.data
    assert b"Olut" in response.data


def test_front_page_shows_warehouse_balance_and_capacity(client):
    """The warehouse list shows both its current balance and capacity."""
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/0/lisaa", data={"maara": "4"})

    response = client.get("/")

    assert b"Saldo: 4.0 / 10.0" in response.data


def test_user_can_add_and_remove_goods(client):
    """Warehouse operations update the balance using Varasto rules."""
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    client.post("/varastot/0/lisaa", data={"maara": "8"})
    client.post("/varastot/0/ota", data={"maara": "3"})

    response = client.get("/")

    assert b"Saldo: 5.0 / 10.0" in response.data
