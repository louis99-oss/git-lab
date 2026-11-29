"""Tworzy schemat bazy movies.db i ładuje do niej dane z plików CSV.

Uruchomienie (jednorazowo, przed startem API):
    python load_data.py
"""
import csv
from pathlib import Path

from database import Base, SessionLocal, engine
from models import Link, Movie, Rating, Tag

DATA_DIR = Path(__file__).parent / "data"


def read_csv(file_name: str) -> list[dict]:
    with open(DATA_DIR / file_name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load() -> None:
    # tabele z danymi tworzymy od zera, żeby skrypt można było puszczać
    # wielokrotnie; tabela users zostaje nietknięta
    data_tables = [model.__table__ for model in (Movie, Link, Rating, Tag)]
    Base.metadata.drop_all(engine, tables=data_tables)
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        db.add_all(
            Movie(id=int(row["movieId"]), title=row["title"],
                  genres=row["genres"])
            for row in read_csv("movies.csv")
        )
        db.add_all(
            Link(movie_id=int(row["movieId"]), imdb_id=row["imdbId"],
                 tmdb_id=int(row["tmdbId"]) if row["tmdbId"] else None)
            for row in read_csv("links.csv")
        )
        db.add_all(
            Rating(user_id=int(row["userId"]), movie_id=int(row["movieId"]),
                   rating=float(row["rating"]),
                   timestamp=int(row["timestamp"]))
            for row in read_csv("ratings.csv")
        )
        db.add_all(
            Tag(user_id=int(row["userId"]), movie_id=int(row["movieId"]),
                tag=row["tag"], timestamp=int(row["timestamp"]))
            for row in read_csv("tags.csv")
        )
        db.commit()

        for model in (Movie, Link, Rating, Tag):
            print(f"{model.__tablename__}: {db.query(model).count()}")


if __name__ == "__main__":
    load()
