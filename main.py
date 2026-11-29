"""API (FastAPI) zwracające dane o filmach z plików CSV.

Uruchomienie:
    uvicorn main:app --reload
i w przeglądarce: http://127.0.0.1:8000/movies
(dokumentacja Swagger: http://127.0.0.1:8000/docs)
"""
import csv
from pathlib import Path

from fastapi import FastAPI

from models import Link, Movie, Rating, Tag

DATA_DIR = Path(__file__).parent / "data"

app = FastAPI()


def read_csv(file_name: str) -> list[dict]:
    with open(DATA_DIR / file_name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


@app.get("/")
def hello() -> dict:
    return {"hello": "world"}


@app.get("/movies")
def get_movies() -> list[dict]:
    movies = []
    for row in read_csv("movies.csv"):
        movie = Movie(int(row["movieId"]), row["title"], row["genres"])
        movies.append(movie.__dict__)
    return movies


@app.get("/links")
def get_links() -> list[dict]:
    links = []
    for row in read_csv("links.csv"):
        tmdb_id = int(row["tmdbId"]) if row["tmdbId"] else None
        link = Link(int(row["movieId"]), row["imdbId"], tmdb_id)
        links.append(link.__dict__)
    return links


@app.get("/ratings")
def get_ratings() -> list[dict]:
    ratings = []
    for row in read_csv("ratings.csv"):
        rating = Rating(int(row["userId"]), int(row["movieId"]),
                        float(row["rating"]), int(row["timestamp"]))
        ratings.append(rating.__dict__)
    return ratings


@app.get("/tags")
def get_tags() -> list[dict]:
    tags = []
    for row in read_csv("tags.csv"):
        tag = Tag(int(row["userId"]), int(row["movieId"]), row["tag"],
                  int(row["timestamp"]))
        tags.append(tag.__dict__)
    return tags
