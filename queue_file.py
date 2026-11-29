"""Wspólna logika kolejki opartej na pliku CSV.

Każdy rekord w pliku to jedna praca (np. jedna rozmowa telefoniczna)
o statusie: pending, in_progress albo done.
Dostęp do pliku jest chroniony blokadą (fcntl.flock), żeby kilku
konsumerów nie pobrało tej samej pracy.
"""
import csv
import fcntl
import os
from contextlib import contextmanager
from datetime import datetime

QUEUE_FILE = "queue.csv"
LOCK_FILE = "queue.lock"
FIELDS = ["id", "status", "consumer", "created_at", "updated_at"]

PENDING = "pending"
IN_PROGRESS = "in_progress"
DONE = "done"


@contextmanager
def locked():
    """Blokada na wyłączność - tylko jeden proces naraz czyta/zapisuje."""
    with open(LOCK_FILE, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def read_jobs() -> list[dict]:
    if not os.path.exists(QUEUE_FILE):
        return []
    with open(QUEUE_FILE, newline="") as file:
        return list(csv.DictReader(file))


def write_jobs(jobs: list[dict]) -> None:
    # zapis do pliku tymczasowego + rename, żeby nie zostawić
    # uszkodzonego pliku, gdy proces zostanie przerwany w trakcie
    tmp_file = QUEUE_FILE + ".tmp"
    with open(tmp_file, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(jobs)
    os.replace(tmp_file, QUEUE_FILE)


def add_job() -> int:
    """Dodaje nową pracę ze statusem pending i zwraca jej id."""
    with locked():
        jobs = read_jobs()
        job_id = max((int(job["id"]) for job in jobs), default=0) + 1
        jobs.append({
            "id": job_id,
            "status": PENDING,
            "consumer": "",
            "created_at": now(),
            "updated_at": now(),
        })
        write_jobs(jobs)
    return job_id


def take_job(consumer: str) -> dict | None:
    """Pobiera pierwszą pracę pending i zmienia jej status na in_progress."""
    with locked():
        jobs = read_jobs()
        for job in jobs:
            if job["status"] == PENDING:
                job["status"] = IN_PROGRESS
                job["consumer"] = consumer
                job["updated_at"] = now()
                write_jobs(jobs)
                return job
    return None


def finish_job(job_id: str) -> None:
    """Oznacza pracę jako done."""
    with locked():
        jobs = read_jobs()
        for job in jobs:
            if job["id"] == job_id:
                job["status"] = DONE
                job["updated_at"] = now()
        write_jobs(jobs)
