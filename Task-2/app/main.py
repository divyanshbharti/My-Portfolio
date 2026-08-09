"""FastAPI application entry point and HTTP routes."""

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Library Management REST API",
    description="A CRUD API for managing library books.",
    version="1.0.0",
)


@app.get("/", tags=["General"])
def root() -> dict[str, str]:
    return {"message": "Library Management REST API", "docs": "/docs", "redoc": "/redoc"}


@app.get("/health", tags=["General"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/api/v1/books", response_model=schemas.BookResponse, status_code=status.HTTP_201_CREATED, tags=["Books"])
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)) -> models.Book:
    if crud.get_book_by_isbn(db, book.isbn):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A book with this ISBN already exists.")
    try:
        return crud.create_book(db, book)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A book with this ISBN already exists.") from None


@app.get("/api/v1/books", response_model=list[schemas.BookResponse], tags=["Books"])
def read_books(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1, max_length=200),
    db: Session = Depends(get_db),
) -> list[models.Book]:
    return crud.get_books(db, skip, limit, search)


@app.get("/api/v1/books/{book_id}", response_model=schemas.BookResponse, tags=["Books"])
def read_book(book_id: int, db: Session = Depends(get_db)) -> models.Book:
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")
    return book


@app.put("/api/v1/books/{book_id}", response_model=schemas.BookResponse, tags=["Books"])
def update_book(book_id: int, payload: schemas.BookUpdate, db: Session = Depends(get_db)) -> models.Book:
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")
    if payload.isbn and payload.isbn != book.isbn and crud.get_book_by_isbn(db, payload.isbn):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A book with this ISBN already exists.")
    try:
        return crud.update_book(db, book, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A book with this ISBN already exists.") from None


@app.delete("/api/v1/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response, tags=["Books"])
def delete_book(book_id: int, db: Session = Depends(get_db)) -> Response:
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")
    crud.delete_book(db, book)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
