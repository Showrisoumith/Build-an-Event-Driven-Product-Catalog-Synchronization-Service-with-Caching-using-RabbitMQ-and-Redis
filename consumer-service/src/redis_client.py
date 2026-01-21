import os
import redis

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=0,
    decode_responses=True
)


def get_cached_product(product_id: str):
    return redis_client.hgetall(f"product:{product_id}")


def update_product_cache(product_id: str, name: str, price: float):
    redis_client.hset(
        f"product:{product_id}",
        mapping={
            "id": product_id,
            "name": name,
            "price": str(price),
        }
    )
    redis_client.expire(f"product:{product_id}", 3600)


def invalidate_product_cache(product_id: str):
    redis_client.delete(f"product:{product_id}")
