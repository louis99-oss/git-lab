"""Połączenie z bazą SQLite przez SQLAlchemy."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = "sqlite:///movies.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """Zależność FastAPI - otwiera sesję na czas jednego requestu."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
