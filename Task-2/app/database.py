"""Database configuration and the FastAPI session dependency."""

import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Load local development settings without committing secrets to source control.
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./library.db")

# SQLite needs this option because FastAPI can handle requests in different threads.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Base class inherited by every SQLAlchemy model."""


def get_db() -> Generator[Session, None, None]:
    """Provide one database session per request and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
