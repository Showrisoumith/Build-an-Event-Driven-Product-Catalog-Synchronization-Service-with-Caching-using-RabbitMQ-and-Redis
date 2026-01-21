from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class ProductPriceUpdatedEvent(BaseModel):
    """
    Event emitted whenever a product price is updated.
    This event is consumed asynchronously by downstream services.
    """

    productId: str
    oldPrice: float
    newPrice: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    correlationId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    eventType: str = "ProductPriceUpdated"
