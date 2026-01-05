from sqlmodel import Field, SQLModel, Relationship
from typing import TYPE_CHECKING, Optional
from datetime import datetime

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.rfi import RFI


# Base Attachment model
class AttachmentBase(SQLModel):
    filename: str = Field(max_length=255)
    original_filename: str = Field(max_length=255)
    file_path: str = Field(max_length=500)
    file_size: int | None = None
    mime_type: str | None = Field(None, max_length=100)


# Database model (table=True)
class Attachment(AttachmentBase, table=True):
    __tablename__ = "attachments"

    id: int | None = Field(default=None, primary_key=True)
    rfi_id: int = Field(foreign_key="rfis.id")
    uploaded_by: int | None = Field(None, foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships - must use Optional[] for SQLAlchemy compatibility
    rfi: Optional["RFI"] = Relationship(back_populates="attachments")
    uploader: Optional["User"] = Relationship(back_populates="uploaded_attachments")


# Response model for attachment info
class AttachmentPublic(AttachmentBase):
    id: int
    rfi_id: int
    uploaded_by: int | None
    created_at: datetime
