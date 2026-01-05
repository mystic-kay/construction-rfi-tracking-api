from sqlmodel import Field, SQLModel, Relationship
from pydantic import EmailStr
from typing import TYPE_CHECKING, Optional
from datetime import datetime

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.rfi import RFI, RFIResponse
    from app.models.attachment import Attachment


# Base model with shared fields
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    full_name: str = Field(max_length=255)
    role: str = Field(default="contractor", max_length=50)


# Database model (table=True)
class User(UserBase, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    hashed_password: str = Field(max_length=255)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships - must use Optional[] for SQLAlchemy compatibility
    created_projects: list["Project"] = Relationship(back_populates="creator", sa_relationship_kwargs={"foreign_keys": "Project.created_by"})
    created_rfis: list["RFI"] = Relationship(back_populates="creator", sa_relationship_kwargs={"foreign_keys": "RFI.created_by"})
    assigned_rfis: list["RFI"] = Relationship(back_populates="assignee", sa_relationship_kwargs={"foreign_keys": "RFI.assigned_to"})
    rfi_responses: list["RFIResponse"] = Relationship(back_populates="user")
    uploaded_attachments: list["Attachment"] = Relationship(back_populates="uploader")


# Request model for creating a user
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=100)


# Request model for updating a user
class UserUpdate(SQLModel):
    email: EmailStr | None = None
    full_name: str | None = None
    role: str | None = None
    is_active: bool | None = None
    password: str | None = Field(None, min_length=8, max_length=100)


# Response model (public data)
class UserPublic(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


# Minimal model for lists/dropdowns
class UserMinimal(SQLModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
