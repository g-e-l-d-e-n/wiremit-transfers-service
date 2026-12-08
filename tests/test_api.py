import pytest


def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_create_transfer_calculates_fee_and_total(client):
    response = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 100}
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["amount"] == "100.00"
    assert body["fee"] == "3.00"
    assert body["total"] == "103.00"
    assert body["status"] == "PENDING"


def test_create_transfer_applies_minimum_fee(client):
    response = client.post(
        "/transfers", json={"customerId": 1, "recipientId": 1, "amount": 50}
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["fee"] == "2.00"
    assert body["total"] == "52.00"


@pytest.mark.parametrize("payload, message", [
    ({"customerId": 1, "recipientId": 1, "amount": 5}, "between 10 and 1000"),
    ({"customerId": 1, "recipientId": 1, "amount": 1000.01}, "between 10 and 1000"),
    ({"customerId": 1, "recipientId": 1, "amount": "abc"}, "must be a number"),
    ({"customerId": 1, "recipientId": 1}, "amount is required"),
    ({"customerId": 99, "recipientId": 1, "amount": 100}, "customer does not exist"),
    ({"customerId": 1, "recipientId": 3, "amount": 100}, "does not belong"),
])
def test_create_transfer_rejects_invalid_input(client, payload, message):
    response = client.post("/transfers", json=payload)
    assert response.status_code == 400
    assert message in response.get_json()["error"]


def test_create_transfer_rejects_body_that_is_not_json(client):
    response = client.post(
        "/transfers", data="not json", content_type="application/json"
    )
    assert response.status_code == 400


def test_get_transfer_returns_existing_transfer(client):
    response = client.get("/transfers/3")
    assert response.status_code == 200
    body = response.get_json()
    assert body["id"] == 3
    assert body["status"] == "PENDING"


def test_get_transfer_returns_404_when_missing(client):
    assert client.get("/transfers/9999").status_code == 404


def test_cancel_pending_transfer(client):
    response = client.patch("/transfers/3/cancel")
    assert response.status_code == 200
    assert response.get_json()["status"] == "CANCELLED"


def test_cancel_transfer_that_is_not_pending_returns_409(client):
    response = client.patch("/transfers/1/cancel")  # transfer 1 is PAID
    assert response.status_code == 409


def test_cancel_twice_returns_409_the_second_time(client):
    assert client.patch("/transfers/3/cancel").status_code == 200
    assert client.patch("/transfers/3/cancel").status_code == 409


def test_cancel_missing_transfer_returns_404(client):
    assert client.patch("/transfers/9999/cancel").status_code == 404


def test_customer_transfers_are_newest_first(client):
    response = client.get("/customers/1/transfers")
    assert response.status_code == 200
    ids = [t["id"] for t in response.get_json()]
    assert ids == [3, 4, 2, 1]


def test_customer_transfers_can_be_filtered_by_status(client):
    response = client.get("/customers/1/transfers?status=PAID")
    assert response.status_code == 200
    assert [t["id"] for t in response.get_json()] == [2, 1]


def test_customer_transfers_rejects_unknown_status(client):
    assert client.get("/customers/1/transfers?status=BOGUS").status_code == 400


def test_customer_transfers_returns_404_for_unknown_customer(client):
    assert client.get("/customers/99/transfers").status_code == 404