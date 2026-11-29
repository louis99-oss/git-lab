from datetime import datetime, timedelta, timezone

import jwt

from auth import ALGORITHM, ROLE_ADMIN, SECRET_KEY, verify_password
from models import User
from tests.conftest import ADMIN_PASSWORD, USER_PASSWORD, USERS


# ---------- /login ----------

def test_login_success_returns_valid_token(anon_client):
    response = anon_client.post(
        "/login", json={"username": "admin", "password": ADMIN_PASSWORD})

    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    payload = jwt.decode(data["access_token"], SECRET_KEY,
                         algorithms=[ALGORITHM])
    assert payload["sub"] == "admin"
    assert payload["user_id"] == 1
    assert payload["roles"] == [ROLE_ADMIN]
    assert payload["exp"] > payload["iat"]


def test_login_wrong_password(anon_client):
    response = anon_client.post(
        "/login", json={"username": "admin", "password": "zle_haslo"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_login_unknown_user(anon_client):
    response = anon_client.post(
        "/login", json={"username": "nie_ma", "password": USER_PASSWORD})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_token_from_login_gives_access(anon_client):
    token = anon_client.post(
        "/login", json={"username": "jan", "password": USER_PASSWORD}
    ).json()["access_token"]

    response = anon_client.get(
        "/movies", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert len(response.json()) == 3


# ---------- zabezpieczenie endpointów ----------

def test_endpoint_without_token(anon_client):
    response = anon_client.get("/movies")

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing token"


def test_endpoint_with_invalid_signature(anon_client):
    token = jwt.encode({"sub": "admin"}, "inny_klucz", algorithm=ALGORITHM)

    response = anon_client.get(
        "/movies", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"


def test_endpoint_with_expired_token(anon_client):
    expired = datetime.now(timezone.utc) - timedelta(minutes=1)
    token = jwt.encode({"sub": "admin", "exp": expired}, SECRET_KEY,
                       algorithm=ALGORITHM)

    response = anon_client.get(
        "/movies", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Token expired"


# ---------- /users ----------

def test_create_user_as_admin(client, db_session):
    payload = {"username": "ola", "password": "tajne", "roles": []}

    response = client.post("/users", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "ola"
    assert data["roles"] == []
    assert "password" not in data and "hashed_password" not in data
    user = db_session.query(User).filter_by(username="ola").one()
    assert user.hashed_password != "tajne"
    assert verify_password("tajne", user.hashed_password)
    assert db_session.query(User).count() == len(USERS) + 1


def test_created_user_can_login(client, anon_client):
    client.post("/users", json={"username": "ola", "password": "tajne"})
    anon_client.headers.pop("Authorization")

    response = anon_client.post(
        "/login", json={"username": "ola", "password": "tajne"})

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_create_user_duplicate(client, db_session):
    response = client.post(
        "/users", json={"username": "jan", "password": "x"})

    assert response.status_code == 409
    assert db_session.query(User).count() == len(USERS)


def test_create_user_without_admin_role(user_client, db_session):
    response = user_client.post(
        "/users", json={"username": "ola", "password": "tajne"})

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin role required"
    assert db_session.query(User).count() == len(USERS)


def test_create_user_without_token(anon_client, db_session):
    response = anon_client.post(
        "/users", json={"username": "ola", "password": "tajne"})

    assert response.status_code == 401
    assert db_session.query(User).count() == len(USERS)


# ---------- /user_details ----------

def test_user_details_returns_token_payload(user_client):
    response = user_client.get("/user_details")

    assert response.status_code == 200
    data = response.json()
    assert data["sub"] == "jan"
    assert data["user_id"] == 2
    assert data["roles"] == []
    assert "exp" in data


def test_user_details_without_token(anon_client):
    response = anon_client.get("/user_details")

    assert response.status_code == 401
