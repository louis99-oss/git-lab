"""Wspólna logika kolejki opartej na RabbitMQ.

Status pracy wynika z tego, gdzie jest wiadomość:
- pending      - wiadomość czeka w kolejce (w panelu Rabbita: "Ready"),
- in_progress  - konsumer pobrał wiadomość, ale jej nie potwierdził
                 (w panelu Rabbita: "Unacked"),
- done         - konsumer potwierdził wiadomość (ack) i znika ona z kolejki.
Jeśli konsumer padnie w trakcie pracy (brak ack), Rabbit odda pracę
z powrotem do kolejki - nic nie ginie.
"""
import os

import pika

RABBIT_HOST = os.getenv("RABBIT_HOST", "localhost")
# port 8081 - tak jak w docker-compose.yml (8081 -> 5672 w kontenerze)
RABBIT_PORT = int(os.getenv("RABBIT_PORT", "8081"))
QUEUE_NAME = "calls"

PENDING = "pending"
IN_PROGRESS = "in_progress"
DONE = "done"


def connect() -> tuple[pika.BlockingConnection, pika.channel.Channel]:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBIT_HOST, port=RABBIT_PORT)
    )
    channel = connection.channel()
    # durable=True - kolejka przetrwa restart Rabbita
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    return connection, channel
