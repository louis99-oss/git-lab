from models import Tag
from tests.conftest import TAGS


def test_get_tags_returns_all_fixtures(client):
    response = client.get("/tags")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == len(TAGS)
    assert {tag["tag"] for tag in data} == {"funny", "classic"}


def test_get_tag_by_id(client):
    response = client.get("/tags/1")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["tag"] == "funny"
    assert data["movie_id"] == 1


def test_get_tag_not_found(client):
    response = client.get("/tags/999")

    assert response.status_code == 404


def test_create_tag(client, db_session):
    payload = {"user_id": 7, "movie_id": 2, "tag": "jungle",
               "timestamp": 1700000000}

    response = client.post("/tags", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["tag"] == "jungle"
    assert db_session.query(Tag).count() == len(TAGS) + 1
    assert db_session.get(Tag, data["id"]).user_id == 7


def test_create_tag_for_missing_movie(client, db_session):
    payload = {"user_id": 7, "movie_id": 999, "tag": "x",
               "timestamp": 1700000000}

    response = client.post("/tags", json=payload)

    assert response.status_code == 404
    assert db_session.query(Tag).count() == len(TAGS)


def test_update_tag(client, db_session):
    payload = {"user_id": 2, "movie_id": 1, "tag": "pixar",
               "timestamp": 1700000000}

    response = client.put("/tags/1", json=payload)

    assert response.status_code == 200
    assert response.json() == {"id": 1, **payload}
    db_session.expire_all()
    assert db_session.get(Tag, 1).tag == "pixar"


def test_update_tag_not_found(client):
    payload = {"user_id": 2, "movie_id": 1, "tag": "pixar",
               "timestamp": 1700000000}

    response = client.put("/tags/999", json=payload)

    assert response.status_code == 404


def test_delete_tag(client, db_session):
    response = client.delete("/tags/2")

    assert response.status_code == 204
    assert db_session.get(Tag, 2) is None
    assert db_session.query(Tag).count() == len(TAGS) - 1


def test_delete_tag_not_found(client):
    response = client.delete("/tags/999")

    assert response.status_code == 404
