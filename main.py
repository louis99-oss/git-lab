"""API do liczenia osób na zdjęciu - wersja synchroniczna i z kolejką.

POST /analyze_img_sync  - analiza w samym endpoincie (kroki 1-4 zadania);
                          przy wielu równoczesnych requestach API się dławi.
POST /analyze_img       - producer: tylko zapisuje pracę i wrzuca ją na
                          kolejkę RabbitMQ, odpowiada od razu (202).
GET  /analyze_img/{id}  - status pracy i wynik (liczba osób).

Uruchomienie:
    docker compose up -d
    uvicorn main:app --reload
    python consumer.py      # w osobnym terminalu, można n razy
"""
import json

import pika
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

from database import PENDING, Job, SessionLocal
from detector import analyze_url
from rabbit import QUEUE_NAME, connect

app = FastAPI()


class AnalyzeIn(BaseModel):
    url: str


@app.post("/analyze_img_sync")
def analyze_img_sync(data: AnalyzeIn) -> dict:
    try:
        people_count = analyze_url(data.url)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))
    return {"url": data.url, "people_count": people_count}


@app.post("/analyze_img", status_code=status.HTTP_202_ACCEPTED)
def analyze_img(data: AnalyzeIn) -> dict:
    with SessionLocal() as db:
        job = Job(url=data.url, status=PENDING)
        db.add(job)
        db.commit()
        job_id = job.id

    connection, channel = connect()
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=json.dumps({"job_id": job_id, "url": data.url}),
        properties=pika.BasicProperties(delivery_mode=2),
    )
    connection.close()
    return {"job_id": job_id, "status": PENDING}


@app.get("/analyze_img/{job_id}")
def get_result(job_id: int) -> dict:
    with SessionLocal() as db:
        job = db.get(Job, job_id)
        if job is None:
            raise HTTPException(status_code=404,
                                detail=f"Job {job_id} not found")
        return {
            "job_id": job.id,
            "url": job.url,
            "status": job.status,
            "people_count": job.people_count,
            "error": job.error,
        }
