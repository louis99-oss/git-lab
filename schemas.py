"""Schematy Pydantic - określają, jak dane wyglądają w JSON-ie."""
from pydantic import BaseModel, ConfigDict


class MovieOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    genres: str


class LinkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    movie_id: int
    imdb_id: str
    tmdb_id: int | None


class RatingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    movie_id: int
    rating: float
    timestamp: int


class TagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    movie_id: int
    tag: str
    timestamp: int
