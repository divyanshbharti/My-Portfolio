"""Database operations kept separate from HTTP route handlers."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from . import models, schemas


def get_book(db: Session, book_id: int) -> models.Book | None:
    return db.get(models.Book, book_id)


def get_book_by_isbn(db: Session, isbn: str) -> models.Book | None:
    return db.scalar(select(models.Book).where(models.Book.isbn == isbn))


def get_books(db: Session, skip: int, limit: int, search: str | None = None) -> list[models.Book]:
    statement = select(models.Book)
    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                models.Book.title.ilike(term),
                models.Book.author.ilike(term),
                models.Book.category.ilike(term),
                models.Book.isbn.ilike(term),
            )
        )
    return list(db.scalars(statement.order_by(models.Book.id).offset(skip).limit(limit)))


def create_book(db: Session, book: schemas.BookCreate) -> models.Book:
    db_book = models.Book(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def update_book(db: Session, db_book: models.Book, book: schemas.BookUpdate) -> models.Book:
    for field, value in book.model_dump(exclude_unset=True).items():
        setattr(db_book, field, value)
    db.commit()
    db.refresh(db_book)
    return db_book


def delete_book(db: Session, db_book: models.Book) -> None:
    db.delete(db_book)
    db.commit()
