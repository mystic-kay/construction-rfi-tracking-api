from sqlmodel import Field, SQLModel, Relationship
from typing import TYPE_CHECKING, Optional
from datetime import date, datetime

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.project import Project
    from app.models.attachment import Attachment


# Base RFI model with shared fields
class RFIBase(SQLModel):
    subject: str = Field(min_length=1, max_length=500)
    question: str = Field(min_length=1)
    specification_section: str | None = Field(None, max_length=100)
    drawing_reference: str | None = Field(None, max_length=255)
    assigned_to: int | None = Field(None, foreign_key="users.id")
    priority: str = Field(default="normal", max_length=50)
    due_date: date | None = None
    cost_impact: bool = Field(default=False)
    schedule_impact: bool = Field(default=False)


# Database model (table=True)
class RFI(RFIBase, table=True):
    __tablename__ = "rfis"

    id: int | None = Field(default=None, primary_key=True)
    rfi_number: str = Field(unique=True, index=True, max_length=50)
    project_id: int = Field(foreign_key="projects.id")
    created_by: int = Field(foreign_key="users.id")
    status: str = Field(default="open", index=True, max_length=50)  # open, pending, closed
    response: str | None = None
    responded_by: int | None = Field(None, foreign_key="users.id")
    responded_at: datetime | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships - must use Optional[] for SQLAlchemy compatibility
    project: Optional["Project"] = Relationship(back_populates="rfis")
    creator: Optional["User"] = Relationship(back_populates="created_rfis", sa_relationship_kwargs={"foreign_keys": "[RFI.created_by]"})
    assignee: Optional["User"] = Relationship(back_populates="assigned_rfis", sa_relationship_kwargs={"foreign_keys": "[RFI.assigned_to]"})
    responder: Optional["User"] = Relationship(sa_relationship_kwargs={"foreign_keys": "[RFI.responded_by]"})
    responses: list["RFIResponse"] = Relationship(back_populates="rfi", sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    attachments: list["Attachment"] = Relationship(back_populates="rfi", sa_relationship_kwargs={"cascade": "all, delete-orphan"})


# Request model for creating an RFI
class RFICreate(RFIBase):
    project_id: int


# Request model for updating an RFI
class RFIUpdate(SQLModel):
    subject: str | None = Field(None, min_length=1, max_length=500)
    question: str | None = Field(None, min_length=1)
    specification_section: str | None = Field(None, max_length=100)
    drawing_reference: str | None = Field(None, max_length=255)
    assigned_to: int | None = None
    status: str | None = None
    priority: str | None = None
    due_date: date | None = None
    cost_impact: bool | None = None
    schedule_impact: bool | None = None


# Base RFI Response model
class RFIResponseBase(SQLModel):
    response_text: str = Field(min_length=1)
    is_official_response: bool = Field(default=False)


# Database model for RFI Response (table=True)
class RFIResponse(RFIResponseBase, table=True):
    __tablename__ = "rfi_responses"

    id: int | None = Field(default=None, primary_key=True)
    rfi_id: int = Field(foreign_key="rfis.id")
    user_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships - must use Optional[] for SQLAlchemy compatibility
    rfi: Optional["RFI"] = Relationship(back_populates="responses")
    user: Optional["User"] = Relationship(back_populates="rfi_responses")


# Request model for creating RFI response
class RFIResponseCreate(RFIResponseBase):
    pass


# Response model for RFI Response with user info
class RFIResponsePublic(RFIResponseBase):
    id: int
    rfi_id: int
    user_id: int
    created_at: datetime


# Response model for full RFI with nested data
class RFIPublic(RFIBase):
    id: int
    rfi_number: str
    project_id: int
    created_by: int
    status: str
    response: str | None = None
    responded_by: int | None = None
    responded_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


# Minimal RFI model for lists
class RFIMinimal(SQLModel):
    id: int
    rfi_number: str
    subject: str
    project_id: int
    status: str
    priority: str
    assigned_to: int | None = None
    due_date: date | None = None
    created_at: datetime
