"""Fixtury do testów integracyjnych.

Każdy test dostaje świeżą bazę SQLite w pamięci (nie rusza movies.db),
wypełnioną małym, znanym zestawem danych. Zależność get_db w aplikacji
jest podmieniana, więc requesty z TestClient trafiają do bazy testowej.

Klienci:
- client      - zalogowany administrator (token z rolą ROLE_ADMIN),
- user_client - zalogowany zwykły użytkownik (bez ról),
- anon_client - bez tokena.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from auth import ROLE_ADMIN, create_token, hash_password
from database import Base, get_db
from main import app
from models import Link, Movie, Rating, Tag, User

MOVIES = [
    Movie(id=1, title="Toy Story (1995)",
          genres="Adventure|Animation|Children|Comedy|Fantasy"),
    Movie(id=2, title="Jumanji (1995)", genres="Adventure|Children|Fantasy"),
    Movie(id=3, title="Heat (1995)", genres="Action|Crime|Thriller"),
]
LINKS = [
    Link(movie_id=1, imdb_id="0114709", tmdb_id=862),
    Link(movie_id=2, imdb_id="0113497", tmdb_id=8844),
]
RATINGS = [
    Rating(id=1, user_id=1, movie_id=1, rating=4.0, timestamp=964982703),
    Rating(id=2, user_id=1, movie_id=3, rating=4.5, timestamp=964981247),
    Rating(id=3, user_id=2, movie_id=2, rating=3.0, timestamp=964982224),
]
TAGS = [
    Tag(id=1, user_id=2, movie_id=1, tag="funny", timestamp=1445714994),
    Tag(id=2, user_id=2, movie_id=3, tag="classic", timestamp=1445714996),
]
ADMIN_PASSWORD = "admin123"
USER_PASSWORD = "haslo123"
# hashujemy raz na cały moduł - bcrypt jest celowo wolny
USERS = [
    User(id=1, username="admin",
         hashed_password=hash_password(ADMIN_PASSWORD), roles=[ROLE_ADMIN]),
    User(id=2, username="jan",
         hashed_password=hash_password(USER_PASSWORD), roles=[]),
]


@pytest.fixture
def db_session():
    # StaticPool - jedno połączenie, żeby baza w pamięci była wspólna
    # dla testu i dla aplikacji
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()

    for rows in (MOVIES, LINKS, RATINGS, TAGS, USERS):
        for row in rows:
            # kopia obiektu - każdy test dostaje własne, świeże instancje
            data = {c.name: getattr(row, c.name)
                    for c in row.__table__.columns}
            session.add(type(row)(**data))
    session.commit()

    yield session

    session.close()
    engine.dispose()


@pytest.fixture
def anon_client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def client(anon_client):
    token = create_token(1, "admin", [ROLE_ADMIN])
    anon_client.headers["Authorization"] = f"Bearer {token}"
    return anon_client


@pytest.fixture
def user_client(anon_client):
    token = create_token(2, "jan", [])
    anon_client.headers["Authorization"] = f"Bearer {token}"
    return anon_client
