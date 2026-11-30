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


@pytest.mark.parametrize("tilavuus", ["ei numero", "-1", "0"])
def test_invalid_capacity_is_rejected(client, tilavuus):
    """A non-numeric or non-positive capacity does not create a warehouse."""
    response = client.post(
        "/varastot",
        data={"nimi": "Virheellinen", "tilavuus": tilavuus},
        follow_redirects=True,
    )

    assert b"Virheellinen" not in response.data
    assert (
        "Syötteen tulee olla numero" in response.get_data(as_text=True)
        or "Arvo ei voi olla negatiivinen" in response.get_data(as_text=True)
        or "Tilavuuden tulee olla positiivinen" in response.get_data(as_text=True)
    )


@pytest.mark.parametrize("maara", ["ei numero", "-1"])
@pytest.mark.parametrize("toiminto", ["lisaa", "ota"])
def test_invalid_amount_is_rejected(client, toiminto, maara):
    """A non-numeric or negative amount leaves the balance unchanged."""
    client.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})

    response = client.post(
        f"/varastot/0/{toiminto}",
        data={"maara": maara},
        follow_redirects=True,
    )

    assert varastot[0]["varasto"].saldo == 0
    sivu = response.get_data(as_text=True)
    assert (
        "Syötteen tulee olla numero" in sivu
        or "Arvo ei voi olla negatiivinen" in sivu
    )


@pytest.mark.parametrize("toiminto", ["lisaa", "ota"])
def test_unknown_warehouse_returns_not_found(client, toiminto):
    """Operations against an unknown warehouse return HTTP 404."""
    response = client.post(f"/varastot/99/{toiminto}", data={"maara": "1"})

    assert response.status_code == 404
