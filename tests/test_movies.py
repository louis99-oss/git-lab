from models import Movie
from tests.conftest import MOVIES


def test_get_movies_returns_all_fixtures(client):
    response = client.get("/movies")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == len(MOVIES)
    assert {movie["id"] for movie in data} == {1, 2, 3}


def test_get_movie_by_id(client):
    response = client.get("/movies/2")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 2
    assert data["title"] == "Jumanji (1995)"
    assert data["genres"] == "Adventure|Children|Fantasy"


def test_get_movie_not_found(client):
    response = client.get("/movies/999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_create_movie(client, db_session):
    payload = {"title": "Matrix (1999)", "genres": "Action|Sci-Fi"}

    response = client.post("/movies", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["genres"] == payload["genres"]
    assert db_session.query(Movie).count() == len(MOVIES) + 1
    assert db_session.get(Movie, data["id"]).title == "Matrix (1999)"


def test_create_movie_invalid_payload(client):
    response = client.post("/movies", json={"title": "Bez gatunku"})

    assert response.status_code == 422


def test_update_movie(client, db_session):
    payload = {"title": "Toy Story 2 (1999)", "genres": "Animation"}

    response = client.put("/movies/1", json=payload)

    assert response.status_code == 200
    assert response.json() == {"id": 1, **payload}
    db_session.expire_all()
    movie = db_session.get(Movie, 1)
    assert movie.title == "Toy Story 2 (1999)"
    assert movie.genres == "Animation"


def test_update_movie_not_found(client):
    response = client.put("/movies/999",
                          json={"title": "X", "genres": "Y"})

    assert response.status_code == 404


def test_delete_movie(client, db_session):
    response = client.delete("/movies/3")

    assert response.status_code == 204
    assert db_session.get(Movie, 3) is None
    assert db_session.query(Movie).count() == len(MOVIES) - 1
    assert client.get("/movies/3").status_code == 404


def test_delete_movie_not_found(client):
    response = client.delete("/movies/999")

    assert response.status_code == 404
