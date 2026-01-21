from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from common.events import ProductPriceUpdatedEvent
from rabbitmq import publish_event
from redis_client import get_old_price
from app_logger import get_logger

app = FastAPI(title="Producer Service")
logger = get_logger()


class PriceUpdateRequest(BaseModel):
    newPrice: float


@app.post(
    "/api/products/{productId}/price-update",
    status_code=status.HTTP_202_ACCEPTED
)
async def update_product_price(productId: str, payload: PriceUpdateRequest):
    # 1. Validate input
    if not productId.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="productId must not be empty"
        )

    if payload.newPrice <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="newPrice must be a positive number"
        )

    # 2. Fetch old price (Redis or fallback)
    old_price = get_old_price(productId)

    # 3. Create event
    event = ProductPriceUpdatedEvent(
        productId=productId,
        oldPrice=old_price,
        newPrice=payload.newPrice
    )

    # 4. Publish event
    publish_event(event)

    # 5. Log & return
    logger.info(
        "Price update event published",
        extra={
            "correlationId": event.correlationId,
            "productId": productId,
            "oldPrice": old_price,
            "newPrice": payload.newPrice
        }
    )

    return {"message": "Product price update accepted"}
