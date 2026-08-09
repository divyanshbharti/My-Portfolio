"""Pydantic schemas used to validate API input and serialize output."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Clean Code"])
    author: str = Field(min_length=1, max_length=150, examples=["Robert C. Martin"])
    isbn: str = Field(min_length=10, max_length=20, examples=["9780132350884"])
    category: str = Field(min_length=1, max_length=100, examples=["Programming"])
    description: str | None = Field(default=None, max_length=2000)
    available: bool = True


class BookCreate(BookBase):
    """Fields required to create a book."""


class BookUpdate(BaseModel):
    """All fields are optional so a PUT request can update selected fields."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=150)
    isbn: str | None = Field(default=None, min_length=10, max_length=20)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    available: bool | None = None


class BookResponse(BookBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
