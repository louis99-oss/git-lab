"""Baza SQLite z wynikami analiz (tabela jobs) - SQLAlchemy."""
from sqlalchemy import Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL = "sqlite:///jobs.db"

engine = create_engine(DATABASE_URL, connect_args={"timeout": 30})
SessionLocal = sessionmaker(bind=engine)

PENDING = "pending"
IN_PROGRESS = "in_progress"
DONE = "done"
ERROR = "error"


class Base(DeclarativeBase):
    pass


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    url: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default=PENDING)
    people_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error: Mapped[str | None] = mapped_column(String, nullable=True)


Base.metadata.create_all(engine)
