"""Consumer - pobiera prace z kolejki RabbitMQ, analizuje zdjęcie
i zapisuje wynik do bazy (jobs.db).

Można uruchomić n razy (każdy w osobnym terminalu), żeby szybciej
obsłużyć kolejkę:
    python consumer.py
"""
import json

from database import DONE, ERROR, IN_PROGRESS, Job, SessionLocal
from detector import analyze_url
from rabbit import QUEUE_NAME, connect


def set_status(job_id: int, status: str, **fields) -> None:
    with SessionLocal() as db:
        job = db.get(Job, job_id)
        job.status = status
        for name, value in fields.items():
            setattr(job, name, value)
        db.commit()


def process(job_id: int, url: str) -> None:
    set_status(job_id, IN_PROGRESS)
    try:
        people_count = analyze_url(url)
    except Exception as error:
        set_status(job_id, ERROR, error=str(error))
        print(f"praca {job_id}: błąd - {error}")
        return
    set_status(job_id, DONE, people_count=people_count)
    print(f"praca {job_id}: {people_count} osób")


def on_message(channel, method, properties, body) -> None:
    message = json.loads(body)
    process(message["job_id"], message["url"])
    # potwierdzamy dopiero po zapisaniu wyniku - jeśli consumer padnie
    # w trakcie, Rabbit odda pracę innemu consumerowi
    channel.basic_ack(delivery_tag=method.delivery_tag)


def main() -> None:
    connection, channel = connect()
    # prefetch_count=1 - consumer bierze jedną pracę naraz, więc kilka
    # consumerów dzieli się pracami po równo
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=on_message)
    print("Consumer czeka na prace... (Ctrl+C - koniec)")
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()
    connection.close()


if __name__ == "__main__":
    main()
