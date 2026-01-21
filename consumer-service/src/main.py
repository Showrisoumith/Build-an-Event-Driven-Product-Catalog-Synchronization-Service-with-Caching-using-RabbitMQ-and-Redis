from fastapi import FastAPI, HTTPException
from threading import Thread

from database import SessionLocal
from models import ProductReadModel
from redis_client import get_cached_product, update_product_cache
from consumer import start_consumer

app = FastAPI(title="Consumer Service")


@app.on_event("startup")
def startup_event():
    # Start RabbitMQ consumer in background thread
    thread = Thread(target=start_consumer, daemon=True)
    thread.start()


@app.get("/api/products/{productId}")
def get_product(productId: str):
    # 1. Try Redis
    cached = get_cached_product(productId)
    if cached:
        return {
            "source": "cache",
            "id": cached["id"],
            "name": cached["name"],
            "price": float(cached["price"])
        }

    # 2. Fallback to DB
    db = SessionLocal()
    product = db.query(ProductReadModel).filter_by(id=productId).first()
    db.close()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # 3. Cache result
    update_product_cache(product.id, product.name, float(product.price))

    return {
        "source": "database",
        "id": product.id,
        "name": product.name,
        "price": float(product.price)
    }
