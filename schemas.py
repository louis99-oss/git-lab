"""Schematy Pydantic - określają, jak dane wyglądają w JSON-ie.

*In  - dane przychodzące w requestach POST/PUT,
*Out - dane zwracane przez API (z polem id).
"""
from pydantic import BaseModel, ConfigDict


class MovieIn(BaseModel):
    title: str
    genres: str


class MovieOut(MovieIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class LinkUpdate(BaseModel):
    imdb_id: str
    tmdb_id: int | None = None


class LinkIn(LinkUpdate):
    movie_id: int


class LinkOut(LinkIn):
    model_config = ConfigDict(from_attributes=True)


class RatingIn(BaseModel):
    user_id: int
    movie_id: int
    rating: float
    timestamp: int


class RatingOut(RatingIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class TagIn(BaseModel):
    user_id: int
    movie_id: int
    tag: str
    timestamp: int


class TagOut(TagIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
