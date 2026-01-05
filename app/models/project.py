from sqlmodel import Field, SQLModel, Relationship
from typing import TYPE_CHECKING, Optional
from datetime import date, datetime

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.rfi import RFI


# Base model with shared fields
class ProjectBase(SQLModel):
    name: str = Field(min_length=1, max_length=255)
    project_number: str = Field(unique=True, index=True, min_length=1, max_length=100)
    description: str | None = None
    location: str | None = Field(None, max_length=255)
    start_date: date | None = None
    end_date: date | None = None


# Database model (table=True)
class Project(ProjectBase, table=True):
    __tablename__ = "projects"

    id: int | None = Field(default=None, primary_key=True)
    created_by: int | None = Field(default=None, foreign_key="users.id")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships - must use Optional[] for SQLAlchemy compatibility
    creator: Optional["User"] = Relationship(back_populates="created_projects", sa_relationship_kwargs={"foreign_keys": "[Project.created_by]"})
    rfis: list["RFI"] = Relationship(back_populates="project", sa_relationship_kwargs={"cascade": "all, delete-orphan"})


# Request model for creating a project
class ProjectCreate(ProjectBase):
    pass


# Request model for updating a project
class ProjectUpdate(SQLModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    project_number: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = None
    location: str | None = Field(None, max_length=255)
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool | None = None


# Response model (public data)
class ProjectPublic(ProjectBase):
    id: int
    created_by: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


# Minimal model for lists/dropdowns
class ProjectMinimal(SQLModel):
    id: int
    name: str
    project_number: str
    location: str | None = None
