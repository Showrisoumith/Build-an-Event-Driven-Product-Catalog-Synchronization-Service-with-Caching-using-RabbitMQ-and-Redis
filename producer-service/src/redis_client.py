import os
import redis
def invalidate_product_cache(product_id: str):
    pass


REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=0,
    decode_responses=True
)


def get_old_price(product_id: str) -> float:
    """
    Fetch old price from Redis cache.
    Fallback to mock value if not found.
    """
    try:
        data = redis_client.hgetall(f"product:{product_id}")
        if data and "price" in data:
            return float(data["price"])
    except Exception:
        pass  # Redis failure must NOT break producer

    # Fallback mock price
    return 100.0
