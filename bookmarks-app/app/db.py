"""Database setup.

The database address comes from the DATABASE_URL environment variable,
so the same code can use SQLite on your laptop and Postgres in production.
"""
import os

from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./bookmarks.db")

engine = create_engine(DATABASE_URL)


class Base(DeclarativeBase):
    pass


class Bookmark(Base):
    """One row in the 'bookmarks' table."""

    __tablename__ = "bookmarks"

    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(2000))
    title: Mapped[str] = mapped_column(String(200))


def create_tables() -> None:
    Base.metadata.create_all(engine)


def get_session():
    """Give each request its own database session, closed afterwards."""
    with Session(engine) as session:
        yield session
