from models import Rating
from tests.conftest import RATINGS


def test_get_ratings_returns_all_fixtures(client):
    response = client.get("/ratings")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == len(RATINGS)
    assert {rating["id"] for rating in data} == {1, 2, 3}


def test_get_rating_by_id(client):
    response = client.get("/ratings/2")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 2
    assert data["movie_id"] == 3
    assert data["rating"] == 4.5


def test_get_rating_not_found(client):
    response = client.get("/ratings/999")

    assert response.status_code == 404


def test_create_rating(client, db_session):
    payload = {"user_id": 5, "movie_id": 2, "rating": 5.0,
               "timestamp": 1700000000}

    response = client.post("/ratings", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["rating"] == 5.0
    assert data["user_id"] == 5
    assert db_session.query(Rating).count() == len(RATINGS) + 1
    assert db_session.get(Rating, data["id"]).movie_id == 2


def test_create_rating_for_missing_movie(client, db_session):
    payload = {"user_id": 5, "movie_id": 999, "rating": 5.0,
               "timestamp": 1700000000}

    response = client.post("/ratings", json=payload)

    assert response.status_code == 404
    assert db_session.query(Rating).count() == len(RATINGS)


def test_update_rating(client, db_session):
    payload = {"user_id": 1, "movie_id": 1, "rating": 1.5,
               "timestamp": 1700000000}

    response = client.put("/ratings/1", json=payload)

    assert response.status_code == 200
    assert response.json() == {"id": 1, **payload}
    db_session.expire_all()
    rating = db_session.get(Rating, 1)
    assert rating.rating == 1.5
    assert rating.timestamp == 1700000000


def test_update_rating_not_found(client):
    payload = {"user_id": 1, "movie_id": 1, "rating": 1.5,
               "timestamp": 1700000000}

    response = client.put("/ratings/999", json=payload)

    assert response.status_code == 404


def test_delete_rating(client, db_session):
    response = client.delete("/ratings/3")

    assert response.status_code == 204
    assert db_session.get(Rating, 3) is None
    assert db_session.query(Rating).count() == len(RATINGS) - 1


def test_delete_rating_not_found(client):
    response = client.delete("/ratings/999")

    assert response.status_code == 404
