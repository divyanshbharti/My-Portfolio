"""Authorized document CRUD, sharing, and version routes."""
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.api.dependencies import get_current_user
from app.database.session import get_db
from app.models.collaborator import Collaborator, CollaboratorRole
from app.models.document import Document
from app.models.document_version import DocumentVersion
from app.models.user import User
from app.schemas.documents import CollaboratorCreate, CollaboratorResponse, DocumentCreate, DocumentResponse, DocumentUpdate, VersionResponse

router = APIRouter(prefix="/api/documents", tags=["documents"])


def access(document: Document, user: User, write: bool = False, owner: bool = False) -> None:
    """Enforce document roles server-side for REST and shared helper callers."""
    if document.owner_id == user.id:
        return
    membership = next((item for item in document.collaborators if item.user_id == user.id), None)
    allowed = membership and (not write or membership.role == CollaboratorRole.EDITOR)
    if owner or not allowed:
        raise HTTPException(status_code=403, detail="You do not have permission for this document")


def get_document(document_id: int, db: Session) -> Document:
    document = db.scalar(select(Document).options(joinedload(Document.collaborators)).where(Document.id == document_id))
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(payload: DocumentCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Document:
    if payload.document_type.value == "note" and payload.language:
        raise HTTPException(status_code=422, detail="Notes cannot have a programming language")
    document_data = payload.model_dump()
    document_data["title"] = payload.title.strip()
    document = Document(**document_data, owner_id=user.id)
    db.add(document); db.flush()
    db.add(DocumentVersion(document_id=document.id, version_number=0, content=document.content, changed_by=user.id))
    db.commit(); db.refresh(document)
    return document


@router.get("", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[Document]:
    statement = select(Document).outerjoin(Collaborator).where((Document.owner_id == user.id) | (Collaborator.user_id == user.id)).order_by(Document.updated_at.desc())
    return list(db.scalars(statement).unique())


@router.get("/{document_id}", response_model=DocumentResponse)
def read_document(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Document:
    document = get_document(document_id, db); access(document, user); return document


@router.put("/{document_id}", response_model=DocumentResponse)
def update_document(document_id: int, payload: DocumentUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Document:
    document = get_document(document_id, db); access(document, user, write=True)
    if payload.expected_revision is not None and payload.expected_revision != document.revision:
        raise HTTPException(status_code=409, detail="Document has a newer revision; synchronize and retry")
    changed = payload.model_dump(exclude_unset=True)
    content_changed = "content" in changed
    for key, value in changed.items():
        if key != "expected_revision": setattr(document, key, value)
    if content_changed:
        document.revision += 1
        db.add(DocumentVersion(document_id=document.id, version_number=document.revision, content=document.content, changed_by=user.id))
    db.commit(); db.refresh(document); return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Response:
    document = get_document(document_id, db); access(document, user, owner=True)
    db.delete(document); db.commit(); return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{document_id}/collaborators", response_model=CollaboratorResponse, status_code=status.HTTP_201_CREATED)
def add_collaborator(document_id: int, payload: CollaboratorCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> CollaboratorResponse:
    document = get_document(document_id, db); access(document, user, owner=True)
    target = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not target: raise HTTPException(status_code=404, detail="User not found")
    if target.id == document.owner_id: raise HTTPException(status_code=409, detail="Owner already has access")
    if db.scalar(select(Collaborator).where(Collaborator.document_id == document_id, Collaborator.user_id == target.id)):
        raise HTTPException(status_code=409, detail="User is already a collaborator")
    membership = Collaborator(document_id=document_id, user_id=target.id, role=payload.role)
    db.add(membership); db.commit(); db.refresh(membership)
    return CollaboratorResponse(id=membership.id, user_id=target.id, role=membership.role, name=target.name, email=target.email)


@router.get("/{document_id}/collaborators", response_model=list[CollaboratorResponse])
def list_collaborators(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[CollaboratorResponse]:
    document = get_document(document_id, db); access(document, user)
    rows = db.execute(select(Collaborator, User).join(User).where(Collaborator.document_id == document_id)).all()
    return [CollaboratorResponse(id=item.id, user_id=item.user_id, role=item.role, name=member.name, email=member.email) for item, member in rows]


@router.delete("/{document_id}/collaborators/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_collaborator(document_id: int, user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Response:
    document = get_document(document_id, db); access(document, user, owner=True)
    membership = db.scalar(select(Collaborator).where(Collaborator.document_id == document_id, Collaborator.user_id == user_id))
    if not membership: raise HTTPException(status_code=404, detail="Collaborator not found")
    db.delete(membership); db.commit(); return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{document_id}/versions", response_model=list[VersionResponse])
def list_versions(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> list[DocumentVersion]:
    document = get_document(document_id, db); access(document, user)
    return list(db.scalars(select(DocumentVersion).where(DocumentVersion.document_id == document_id).order_by(DocumentVersion.version_number.desc())))


@router.get("/{document_id}/versions/{version_id}", response_model=VersionResponse)
def read_version(document_id: int, version_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> DocumentVersion:
    document = get_document(document_id, db); access(document, user)
    version = db.scalar(select(DocumentVersion).where(DocumentVersion.id == version_id, DocumentVersion.document_id == document_id))
    if not version: raise HTTPException(status_code=404, detail="Version not found")
    return version


@router.post("/{document_id}/restore/{version_id}", response_model=DocumentResponse)
def restore_version(document_id: int, version_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Document:
    document = get_document(document_id, db); access(document, user, owner=True)
    version = db.scalar(select(DocumentVersion).where(DocumentVersion.id == version_id, DocumentVersion.document_id == document_id))
    if not version: raise HTTPException(status_code=404, detail="Version not found")
    document.content = version.content; document.revision += 1
    db.add(DocumentVersion(document_id=document.id, version_number=document.revision, content=document.content, changed_by=user.id))
    db.commit(); db.refresh(document); return document
