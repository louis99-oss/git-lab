"""API (FastAPI) zwracające dane o filmach z bazy SQLite (SQLAlchemy).

Uruchomienie:
    python load_data.py      # jednorazowo - tworzy i wypełnia movies.db
    uvicorn main:app --reload
"""
from fastapi import Depends, FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Link, Movie, Rating, Tag
from schemas import LinkOut, MovieOut, RatingOut, TagOut

app = FastAPI()


@app.get("/")
def hello() -> dict:
    return {"hello": "world"}


@app.get("/movies", response_model=list[MovieOut])
def get_movies(db: Session = Depends(get_db)):
    return db.scalars(select(Movie)).all()


@app.get("/links", response_model=list[LinkOut])
def get_links(db: Session = Depends(get_db)):
    return db.scalars(select(Link)).all()


@app.get("/ratings", response_model=list[RatingOut])
def get_ratings(db: Session = Depends(get_db)):
    return db.scalars(select(Rating)).all()


@app.get("/tags", response_model=list[TagOut])
def get_tags(db: Session = Depends(get_db)):
    return db.scalars(select(Tag)).all()
