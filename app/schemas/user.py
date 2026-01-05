from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# Base User schema
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: str = Field(default="contractor", pattern="^(admin|project_manager|contractor|engineer)$")


# Schema for creating a user
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=100)


# Schema for updating a user
class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[str] = Field(None, pattern="^(admin|project_manager|contractor|engineer)$")
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8, max_length=100)


# Schema for user response
class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Schema for user in lists (minimal info)
class UserMinimal(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    
    class Config:
        from_attributes = True
