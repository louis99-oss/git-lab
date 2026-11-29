from models import Link
from tests.conftest import LINKS


def test_get_links_returns_all_fixtures(client):
    response = client.get("/links")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == len(LINKS)
    assert {link["movie_id"] for link in data} == {1, 2}


def test_get_link_by_movie_id(client):
    response = client.get("/links/1")

    assert response.status_code == 200
    assert response.json() == {
        "movie_id": 1, "imdb_id": "0114709", "tmdb_id": 862,
    }


def test_get_link_not_found(client):
    response = client.get("/links/999")

    assert response.status_code == 404


def test_create_link(client, db_session):
    payload = {"movie_id": 3, "imdb_id": "0113277", "tmdb_id": 949}

    response = client.post("/links", json=payload)

    assert response.status_code == 201
    assert response.json() == payload
    assert db_session.query(Link).count() == len(LINKS) + 1
    assert db_session.get(Link, 3).imdb_id == "0113277"


def test_create_link_for_missing_movie(client, db_session):
    payload = {"movie_id": 999, "imdb_id": "1", "tmdb_id": 1}

    response = client.post("/links", json=payload)

    assert response.status_code == 404
    assert db_session.query(Link).count() == len(LINKS)


def test_create_link_duplicate(client):
    payload = {"movie_id": 1, "imdb_id": "1", "tmdb_id": 1}

    response = client.post("/links", json=payload)

    assert response.status_code == 409


def test_update_link(client, db_session):
    payload = {"imdb_id": "7777777", "tmdb_id": None}

    response = client.put("/links/2", json=payload)

    assert response.status_code == 200
    assert response.json() == {"movie_id": 2, **payload}
    db_session.expire_all()
    link = db_session.get(Link, 2)
    assert link.imdb_id == "7777777"
    assert link.tmdb_id is None


def test_update_link_not_found(client):
    response = client.put("/links/999", json={"imdb_id": "1"})

    assert response.status_code == 404


def test_delete_link(client, db_session):
    response = client.delete("/links/1")

    assert response.status_code == 204
    assert db_session.get(Link, 1) is None
    assert client.get("/links/1").status_code == 404


def test_delete_link_not_found(client):
    response = client.delete("/links/999")

    assert response.status_code == 404
