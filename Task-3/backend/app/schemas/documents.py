"""Document, sharing, and history validation schemas."""
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.collaborator import CollaboratorRole
from app.models.document import DocumentType


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    document_type: DocumentType
    language: str | None = Field(default=None, max_length=50)
    content: str = ""


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    content: str | None = None
    language: str | None = Field(default=None, max_length=50)
    expected_revision: int | None = Field(default=None, ge=0)


class DocumentResponse(BaseModel):
    id: int
    title: str
    description: str | None
    document_type: DocumentType
    content: str
    language: str | None
    revision: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class CollaboratorCreate(BaseModel):
    email: str
    role: CollaboratorRole


class CollaboratorResponse(BaseModel):
    id: int
    user_id: int
    role: CollaboratorRole
    name: str
    email: str


class VersionResponse(BaseModel):
    id: int
    version_number: int
    content: str
    changed_by: int
    created_at: datetime
    model_config = {"from_attributes": True}
