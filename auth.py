"""Uwierzytelnianie: hashowanie haseł (bcrypt) i tokeny JWT."""
import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# w praktyce klucz trzymamy w zmiennej środowiskowej, nie w kodzie
SECRET_KEY = os.getenv("SECRET_KEY", "dev_secret_key_change_me_in_production")
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60
ROLE_ADMIN = "ROLE_ADMIN"

bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed_password.encode())


def create_token(user_id: int, username: str, roles: list[str]) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "user_id": user_id,
        "roles": roles,
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    """Zależność: wymaga nagłówka Authorization: Bearer <token>
    i sprawdza podpis oraz ważność tokena. Zwraca payload tokena."""
    if credentials is None:
        raise unauthorized("Missing token")
    try:
        # jwt.decode sprawdza podpis i datę ważności (exp)
        return jwt.decode(credentials.credentials, SECRET_KEY,
                          algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise unauthorized("Token expired")
    except jwt.InvalidTokenError:
        raise unauthorized("Invalid token")


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """Zależność: dodatkowo wymaga roli ROLE_ADMIN w tokenie."""
    if ROLE_ADMIN not in user.get("roles", []):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Admin role required")
    return user
