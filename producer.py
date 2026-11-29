"""Producer - zapisuje do kolejki (bazy SQLite) nowe prace do wykonania.

Przykłady:
    python producer.py              # 1 praca
    python producer.py --count 100  # 100 prac
"""
import argparse

from queue_db import add_job, connect


def main() -> None:
    parser = argparse.ArgumentParser(description="Dodaje prace do kolejki")
    parser.add_argument("--count", type=int, default=1,
                        help="liczba prac do dodania (domyślnie 1)")
    args = parser.parse_args()

    conn = connect()
    for _ in range(args.count):
        job_id = add_job(conn)
        print(f"Dodano pracę {job_id} (pending)")
    conn.close()


if __name__ == "__main__":
    main()
