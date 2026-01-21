import os
import json
import pika
from common.events import ProductPriceUpdatedEvent

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "product_updates"


def publish_event(event: ProductPriceUpdatedEvent) -> None:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()

    # Durable queue
    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=event.json(),
        properties=pika.BasicProperties(
            delivery_mode=2  # make message persistent
        ),
    )

    connection.close()
