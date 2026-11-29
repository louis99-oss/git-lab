"""Połączenie z RabbitMQ (port 8081 - jak w docker-compose.yml)."""
import os

import pika

RABBIT_HOST = os.getenv("RABBIT_HOST", "localhost")
RABBIT_PORT = int(os.getenv("RABBIT_PORT", "8081"))
QUEUE_NAME = "analyze_img"


def connect() -> tuple[pika.BlockingConnection, pika.channel.Channel]:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBIT_HOST, port=RABBIT_PORT)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    return connection, channel
