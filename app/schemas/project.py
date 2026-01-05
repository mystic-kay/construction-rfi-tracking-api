from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime


# Base Project schema
class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    project_number: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None
    location: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None


# Schema for creating a project
class ProjectCreate(ProjectBase):
    pass


# Schema for updating a project
class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    project_number: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    location: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None


# Schema for project response
class Project(ProjectBase):
    id: int
    created_by: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Schema for project in lists (minimal info)
class ProjectMinimal(BaseModel):
    id: int
    name: str
    project_number: str
    location: Optional[str] = None
    
    class Config:
        from_attributes = True
