"""Account model."""

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.collaborator import Collaborator
    from app.models.document import Document
    from app.models.document_version import DocumentVersion


class User(TimestampMixin, Base):
    """A registered user with a unique email address."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    documents: Mapped[list["Document"]] = relationship(back_populates="owner")
    collaborations: Mapped[list["Collaborator"]] = relationship(back_populates="user")
    versions: Mapped[list["DocumentVersion"]] = relationship(back_populates="changed_by_user")
