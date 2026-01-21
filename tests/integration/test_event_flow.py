import time
import requests

PRODUCER_URL = "http://localhost:8002"
CONSUMER_URL = "http://localhost:8001"


def test_end_to_end_price_update_flow():
    product_id = "prod-001"
    new_price = 2599.99

    # 1. Send price update event
    response = requests.post(
        f"{PRODUCER_URL}/api/products/{product_id}/price-update",
        json={"newPrice": new_price}
    )
    assert response.status_code == 202

    # 2. Allow async consumer to process
    time.sleep(2)

    # 3. Fetch updated product
    response = requests.get(
        f"{CONSUMER_URL}/api/products/{product_id}"
    )
    assert response.status_code == 200

    data = response.json()
    assert data["price"] == new_price
