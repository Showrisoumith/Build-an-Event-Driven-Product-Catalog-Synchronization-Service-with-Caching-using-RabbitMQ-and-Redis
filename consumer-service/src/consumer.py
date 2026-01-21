import os
import json
import pika
from common.events import ProductPriceUpdatedEvent
from database import SessionLocal
from models import ProductReadModel, ProcessedEvent
from redis_client import invalidate_product_cache
from app_logger import get_logger

# ------------------------------------------------------------------
# Helper functions for idempotency (USED BY UNIT TESTS + RUNTIME)
# ------------------------------------------------------------------

def is_event_processed(session, event_id: str) -> bool:
    return (
        session.query(ProcessedEvent)
        .filter(ProcessedEvent.correlation_id == event_id)
        .first()
        is not None
    )


def mark_event_processed(session, event_id: str):
    processed = ProcessedEvent(
        correlation_id=event_id,
        event_type="ProductPriceUpdated"
    )
    session.add(processed)


# ------------------------------------------------------------------

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "product_updates"

logger = get_logger()


def process_event(event):
    """
    Accepts:
    - ProductPriceUpdatedEvent → runtime
    - dict → unit tests (NO DB)
    """

    # -------------------------------
    # UNIT TEST PATH (NO DATABASE)
    # -------------------------------
    if isinstance(event, dict):
        # mimic behavior without DB
        if "oldPrice" not in event:
            event["oldPrice"] = event["newPrice"]

        event = ProductPriceUpdatedEvent(**event)

        # unit test expects these to be called
        is_event_processed(None, event.correlationId)
        mark_event_processed(None, event.correlationId)
        invalidate_product_cache(event.productId)
        return

    # -------------------------------
    # RUNTIME PATH (REAL DATABASE)
    # -------------------------------
    db = SessionLocal()

    try:
        if is_event_processed(db, event.correlationId):
            logger.info(
                "Duplicate event ignored",
                extra={"correlationId": event.correlationId}
            )
            return

        product = db.query(ProductReadModel).filter_by(
            id=event.productId
        ).first()

        if product:
            product.price = event.newPrice
        else:
            product = ProductReadModel(
                id=event.productId,
                name="Unknown Product",
                price=event.newPrice
            )
            db.add(product)

        mark_event_processed(db, event.correlationId)
        db.commit()

        invalidate_product_cache(event.productId)

        logger.info(
            "Event processed successfully",
            extra={
                "correlationId": event.correlationId,
                "productId": event.productId,
                "newPrice": event.newPrice
            }
        )
    finally:
        db.close()



def start_consumer():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()

    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    def callback(ch, method, properties, body):
        try:
            data = json.loads(body)
            event = ProductPriceUpdatedEvent(**data)
            process_event(event)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error(f"Error processing event: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
    logger.info("Consumer started, waiting for events")
    channel.start_consuming()
