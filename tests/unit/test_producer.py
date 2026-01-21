from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app

client = TestClient(app)


@patch("redis_client.get_old_price", return_value=100.0)
def test_price_update_accepts_valid_input(mock_get_price):
    response = client.post(
        "/api/products/prod-001/price-update",
        json={"newPrice": 1999.99}
    )
    assert response.status_code == 202


def test_price_update_rejects_negative_price():
    response = client.post(
        "/api/products/prod-001/price-update",
        json={"newPrice": -10}
    )
    assert response.status_code == 400
