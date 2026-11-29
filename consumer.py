"""Consumer - stale działa i wykonuje prace z kolejki (bazy SQLite).

Co POLL_INTERVAL sekund sprawdza tabelę jobs. Gdy znajdzie pracę pending,
zmienia jej status na in_progress, wykonuje ją (WORK_TIME sekund),
a potem ustawia status done.

Przykład (kilku konsumerów - każdy w osobnym terminalu):
    python consumer.py --name c1
    python consumer.py --name c2
"""
import argparse
import os
import time

from queue_db import connect, finish_job, take_job

WORK_TIME = 30
POLL_INTERVAL = 5


def main() -> None:
    parser = argparse.ArgumentParser(description="Wykonuje prace z kolejki")
    parser.add_argument("--name", default=f"consumer-{os.getpid()}",
                        help="nazwa konsumera")
    parser.add_argument("--work-time", type=float, default=WORK_TIME,
                        help="czas wykonania jednej pracy w sekundach")
    args = parser.parse_args()

    conn = connect()
    print(f"[{args.name}] start, czekam na prace...")
    while True:
        job = take_job(conn, args.name)
        if job is None:
            time.sleep(POLL_INTERVAL)
            continue

        print(f"[{args.name}] praca {job['id']}: in_progress")
        time.sleep(args.work_time)
        finish_job(conn, job["id"])
        print(f"[{args.name}] praca {job['id']}: done")


if __name__ == "__main__":
    main()
