"""Document membership and authorization role model."""

import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.document import Document
    from app.models.user import User


class CollaboratorRole(str, enum.Enum):
    EDITOR = "editor"
    VIEWER = "viewer"


class Collaborator(TimestampMixin, Base):
    """A non-owner's permissions for one document."""

    __tablename__ = "collaborators"
    __table_args__ = (UniqueConstraint("document_id", "user_id", name="uq_collaborator_membership"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    role: Mapped[CollaboratorRole] = mapped_column(Enum(CollaboratorRole), nullable=False)

    document: Mapped["Document"] = relationship(back_populates="collaborators")
    user: Mapped["User"] = relationship(back_populates="collaborations")
