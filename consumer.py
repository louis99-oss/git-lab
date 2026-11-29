"""Consumer - stale działa i wykonuje prace z kolejki RabbitMQ.

Co POLL_INTERVAL sekund sprawdza kolejkę (basic_get). Gdy znajdzie pracę,
ma ona status in_progress (wiadomość pobrana, bez potwierdzenia),
konsumer wykonuje ją (WORK_TIME sekund), a potem potwierdza (ack) - done.

Przykład (kilku konsumerów - każdy w osobnym terminalu):
    python consumer.py --name c1
    python consumer.py --name c2
"""
import argparse
import json
import os

from queue_rabbit import DONE, IN_PROGRESS, QUEUE_NAME, connect

WORK_TIME = 30
POLL_INTERVAL = 5


def main() -> None:
    parser = argparse.ArgumentParser(description="Wykonuje prace z kolejki")
    parser.add_argument("--name", default=f"consumer-{os.getpid()}",
                        help="nazwa konsumera")
    parser.add_argument("--work-time", type=float, default=WORK_TIME,
                        help="czas wykonania jednej pracy w sekundach")
    args = parser.parse_args()

    connection, channel = connect()
    print(f"[{args.name}] start, czekam na prace...")
    while True:
        # auto_ack=False - Rabbit usunie wiadomość dopiero po naszym ack
        method, _, body = channel.basic_get(queue=QUEUE_NAME, auto_ack=False)
        if method is None:
            # connection.sleep zamiast time.sleep - połączenie dalej
            # obsługuje heartbeaty, więc Rabbit nas nie rozłączy
            connection.sleep(POLL_INTERVAL)
            continue

        job = json.loads(body)
        print(f"[{args.name}] praca {job['id']}: {IN_PROGRESS}")
        connection.sleep(args.work_time)
        channel.basic_ack(delivery_tag=method.delivery_tag)
        print(f"[{args.name}] praca {job['id']}: {DONE}")


if __name__ == "__main__":
    main()
