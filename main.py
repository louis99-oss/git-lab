"""API (FastAPI + SQLAlchemy) z pełnym CRUD-em dla filmów, linków,
ocen i tagów.

Uruchomienie:
    python load_data.py      # jednorazowo - tworzy i wypełnia movies.db
    uvicorn main:app --reload
"""
from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Link, Movie, Rating, Tag
from schemas import (
    LinkIn,
    LinkOut,
    LinkUpdate,
    MovieIn,
    MovieOut,
    RatingIn,
    RatingOut,
    TagIn,
    TagOut,
)

app = FastAPI()


def get_or_404(db: Session, model, item_id: int):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(status_code=404,
                            detail=f"{model.__name__} {item_id} not found")
    return item


def check_movie_exists(db: Session, movie_id: int) -> None:
    get_or_404(db, Movie, movie_id)


def save(db: Session, item):
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item) -> Response:
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/")
def hello() -> dict:
    return {"hello": "world"}


# ---------- movies ----------

@app.get("/movies", response_model=list[MovieOut])
def get_movies(db: Session = Depends(get_db)):
    return db.scalars(select(Movie)).all()


@app.get("/movies/{movie_id}", response_model=MovieOut)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Movie, movie_id)


@app.post("/movies", response_model=MovieOut,
          status_code=status.HTTP_201_CREATED)
def create_movie(data: MovieIn, db: Session = Depends(get_db)):
    return save(db, Movie(**data.model_dump()))


@app.put("/movies/{movie_id}", response_model=MovieOut)
def update_movie(movie_id: int, data: MovieIn,
                 db: Session = Depends(get_db)):
    movie = get_or_404(db, Movie, movie_id)
    movie.title = data.title
    movie.genres = data.genres
    return save(db, movie)


@app.delete("/movies/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Movie, movie_id))


# ---------- links (kluczem jest movie_id) ----------

@app.get("/links", response_model=list[LinkOut])
def get_links(db: Session = Depends(get_db)):
    return db.scalars(select(Link)).all()


@app.get("/links/{movie_id}", response_model=LinkOut)
def get_link(movie_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Link, movie_id)


@app.post("/links", response_model=LinkOut,
          status_code=status.HTTP_201_CREATED)
def create_link(data: LinkIn, db: Session = Depends(get_db)):
    check_movie_exists(db, data.movie_id)
    if db.get(Link, data.movie_id) is not None:
        raise HTTPException(status_code=409,
                            detail=f"Link {data.movie_id} already exists")
    return save(db, Link(**data.model_dump()))


@app.put("/links/{movie_id}", response_model=LinkOut)
def update_link(movie_id: int, data: LinkUpdate,
                db: Session = Depends(get_db)):
    link = get_or_404(db, Link, movie_id)
    link.imdb_id = data.imdb_id
    link.tmdb_id = data.tmdb_id
    return save(db, link)


@app.delete("/links/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(movie_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Link, movie_id))


# ---------- ratings ----------

@app.get("/ratings", response_model=list[RatingOut])
def get_ratings(db: Session = Depends(get_db)):
    return db.scalars(select(Rating)).all()


@app.get("/ratings/{rating_id}", response_model=RatingOut)
def get_rating(rating_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Rating, rating_id)


@app.post("/ratings", response_model=RatingOut,
          status_code=status.HTTP_201_CREATED)
def create_rating(data: RatingIn, db: Session = Depends(get_db)):
    check_movie_exists(db, data.movie_id)
    return save(db, Rating(**data.model_dump()))


@app.put("/ratings/{rating_id}", response_model=RatingOut)
def update_rating(rating_id: int, data: RatingIn,
                  db: Session = Depends(get_db)):
    rating = get_or_404(db, Rating, rating_id)
    check_movie_exists(db, data.movie_id)
    for field, value in data.model_dump().items():
        setattr(rating, field, value)
    return save(db, rating)


@app.delete("/ratings/{rating_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rating(rating_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Rating, rating_id))


# ---------- tags ----------

@app.get("/tags", response_model=list[TagOut])
def get_tags(db: Session = Depends(get_db)):
    return db.scalars(select(Tag)).all()


@app.get("/tags/{tag_id}", response_model=TagOut)
def get_tag(tag_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Tag, tag_id)


@app.post("/tags", response_model=TagOut,
          status_code=status.HTTP_201_CREATED)
def create_tag(data: TagIn, db: Session = Depends(get_db)):
    check_movie_exists(db, data.movie_id)
    return save(db, Tag(**data.model_dump()))


@app.put("/tags/{tag_id}", response_model=TagOut)
def update_tag(tag_id: int, data: TagIn, db: Session = Depends(get_db)):
    tag = get_or_404(db, Tag, tag_id)
    check_movie_exists(db, data.movie_id)
    for field, value in data.model_dump().items():
        setattr(tag, field, value)
    return save(db, tag)


@app.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Tag, tag_id))
