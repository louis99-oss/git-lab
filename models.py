"""Modele SQLAlchemy - po jednej tabeli na każdy plik CSV."""
from sqlalchemy import JSON, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Movie(Base):
    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    genres: Mapped[str] = mapped_column(String)


class Link(Base):
    __tablename__ = "links"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"),
                                          primary_key=True)
    imdb_id: Mapped[str] = mapped_column(String)
    tmdb_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Rating(Base):
    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"))
    rating: Mapped[float] = mapped_column(Float)
    timestamp: Mapped[int] = mapped_column(Integer)


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"))
    tag: Mapped[str] = mapped_column(String)
    timestamp: Mapped[int] = mapped_column(Integer)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True)
    hashed_password: Mapped[str] = mapped_column(String)
    # lista ról, np. ["ROLE_ADMIN"] - w SQLite zapisywana jako JSON
    roles: Mapped[list[str]] = mapped_column(JSON, default=list)
