"""Producer - wysyła do kolejki RabbitMQ nowe prace do wykonania.

Przykłady:
    python producer.py              # 1 praca
    python producer.py --count 100  # 100 prac
"""
import argparse
import json
import uuid
from datetime import datetime

import pika

from queue_rabbit import PENDING, QUEUE_NAME, connect


def main() -> None:
    parser = argparse.ArgumentParser(description="Dodaje prace do kolejki")
    parser.add_argument("--count", type=int, default=1,
                        help="liczba prac do dodania (domyślnie 1)")
    args = parser.parse_args()

    connection, channel = connect()
    for _ in range(args.count):
        job = {
            "id": uuid.uuid4().hex[:8],
            "status": PENDING,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps(job),
            # delivery_mode=2 - wiadomość zapisywana na dysk (persistent)
            properties=pika.BasicProperties(delivery_mode=2),
        )
        print(f"Dodano pracę {job['id']} ({PENDING})")
    connection.close()


if __name__ == "__main__":
    main()
