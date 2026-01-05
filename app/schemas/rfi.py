from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from app.schemas.user import UserMinimal
from app.schemas.project import ProjectMinimal


# Base RFI schema
class RFIBase(BaseModel):
    subject: str = Field(min_length=1, max_length=500)
    question: str = Field(min_length=1)
    specification_section: Optional[str] = Field(None, max_length=100)
    drawing_reference: Optional[str] = Field(None, max_length=255)
    assigned_to: Optional[int] = None
    priority: str = Field(default="normal", pattern="^(low|normal|high|urgent)$")
    due_date: Optional[date] = None
    cost_impact: bool = False
    schedule_impact: bool = False


# Schema for creating an RFI
class RFICreate(RFIBase):
    project_id: int


# Schema for updating an RFI
class RFIUpdate(BaseModel):
    subject: Optional[str] = Field(None, min_length=1, max_length=500)
    question: Optional[str] = Field(None, min_length=1)
    specification_section: Optional[str] = Field(None, max_length=100)
    drawing_reference: Optional[str] = Field(None, max_length=255)
    assigned_to: Optional[int] = None
    status: Optional[str] = Field(None, pattern="^(open|pending|closed)$")
    priority: Optional[str] = Field(None, pattern="^(low|normal|high|urgent)$")
    due_date: Optional[date] = None
    cost_impact: Optional[bool] = None
    schedule_impact: Optional[bool] = None


# Schema for RFI response (threading)
class RFIResponseBase(BaseModel):
    response_text: str = Field(min_length=1)
    is_official_response: bool = False


class RFIResponseCreate(RFIResponseBase):
    pass


class RFIResponse(RFIResponseBase):
    id: int
    rfi_id: int
    user_id: int
    user: UserMinimal
    created_at: datetime
    
    class Config:
        from_attributes = True


# Schema for attachment info
class AttachmentInfo(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    uploaded_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Schema for full RFI response
class RFI(RFIBase):
    id: int
    rfi_number: str
    project_id: int
    project: ProjectMinimal
    created_by: int
    creator: UserMinimal
    assignee: Optional[UserMinimal] = None
    status: str
    response: Optional[str] = None
    responded_by: Optional[int] = None
    responded_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    responses: List[RFIResponse] = []
    attachments: List[AttachmentInfo] = []
    
    class Config:
        from_attributes = True


# Schema for RFI in lists (minimal info)
class RFIMinimal(BaseModel):
    id: int
    rfi_number: str
    subject: str
    project_id: int
    status: str
    priority: str
    assigned_to: Optional[int] = None
    due_date: Optional[date] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Schema for RFI list with creator info
class RFIList(RFIMinimal):
    project: ProjectMinimal
    creator: UserMinimal
    assignee: Optional[UserMinimal] = None
    
    class Config:
        from_attributes = True
