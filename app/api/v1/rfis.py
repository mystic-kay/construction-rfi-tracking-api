from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional
from datetime import datetime, date
from app.database import get_db
from app.schemas.rfi import (
    RFI as RFISchema,
    RFICreate,
    RFIUpdate,
    RFIList,
    RFIResponse as RFIResponseSchema,
    RFIResponseCreate,
)
from app.models.rfi import RFI, RFIResponse
from app.models.project import Project
from app.models.user import User
from app.api.deps import get_current_user
from app.core.email import (
    send_rfi_created_notification,
    send_rfi_response_notification,
    send_rfi_status_change_notification,
)

router = APIRouter()


def generate_rfi_number(db: Session, project_id: int) -> str:
    """Generate unique RFI number for project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Count existing RFIs for this project
    rfi_count = db.query(RFI).filter(RFI.project_id == project_id).count()
    
    # Generate number: PROJECT_NUMBER-RFI-###
    rfi_number = f"{project.project_number}-RFI-{str(rfi_count + 1).zfill(3)}"
    
    # Ensure uniqueness (in case of race condition)
    while db.query(RFI).filter(RFI.rfi_number == rfi_number).first():
        rfi_count += 1
        rfi_number = f"{project.project_number}-RFI-{str(rfi_count + 1).zfill(3)}"
    
    return rfi_number


@router.post("/", response_model=RFISchema, status_code=status.HTTP_201_CREATED)
async def create_rfi(
    rfi_data: RFICreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new RFI."""
    # Verify project exists
    project = db.query(Project).filter(Project.id == rfi_data.project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Verify assigned user exists if provided
    if rfi_data.assigned_to:
        assignee = db.query(User).filter(User.id == rfi_data.assigned_to).first()
        if not assignee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assigned user not found"
            )
    
    # Generate RFI number
    rfi_number = generate_rfi_number(db, rfi_data.project_id)
    
    # Create RFI
    db_rfi = RFI(
        rfi_number=rfi_number,
        **rfi_data.dict(),
        created_by=current_user.id,
        status="open"
    )
    
    db.add(db_rfi)
    db.commit()
    db.refresh(db_rfi)
    
    # Send email notification to assignee
    if db_rfi.assigned_to:
        assignee = db.query(User).filter(User.id == db_rfi.assigned_to).first()
        if assignee:
            background_tasks.add_task(
                send_rfi_created_notification,
                to_email=assignee.email,
                rfi_number=db_rfi.rfi_number,
                subject=db_rfi.subject,
                project_name=project.name,
                created_by=current_user.full_name,
                assigned_to=assignee.full_name
            )
    
    return db_rfi


@router.get("/", response_model=List[RFIList])
def list_rfis(
    skip: int = 0,
    limit: int = 100,
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[int] = None,
    created_by: Optional[int] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List RFIs with filters."""
    query = db.query(RFI)
    
    # Apply filters
    if project_id is not None:
        query = query.filter(RFI.project_id == project_id)
    
    if status is not None:
        query = query.filter(RFI.status == status)
    
    if priority is not None:
        query = query.filter(RFI.priority == priority)
    
    if assigned_to is not None:
        query = query.filter(RFI.assigned_to == assigned_to)
    
    if created_by is not None:
        query = query.filter(RFI.created_by == created_by)
    
    if search:
        search_filter = or_(
            RFI.rfi_number.ilike(f"%{search}%"),
            RFI.subject.ilike(f"%{search}%"),
            RFI.question.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Order by created date descending
    query = query.order_by(RFI.created_at.desc())
    
    rfis = query.offset(skip).limit(limit).all()
    return rfis


@router.get("/my-rfis", response_model=List[RFIList])
def get_my_rfis(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get RFIs assigned to current user."""
    rfis = db.query(RFI).filter(
        RFI.assigned_to == current_user.id
    ).order_by(RFI.created_at.desc()).offset(skip).limit(limit).all()
    
    return rfis


@router.get("/metrics")
def get_rfi_metrics(
    project_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get RFI metrics and statistics."""
    query = db.query(RFI)
    
    if project_id:
        query = query.filter(RFI.project_id == project_id)
    
    total_rfis = query.count()
    open_rfis = query.filter(RFI.status == "open").count()
    pending_rfis = query.filter(RFI.status == "pending").count()
    closed_rfis = query.filter(RFI.status == "closed").count()
    overdue_rfis = query.filter(
        and_(RFI.due_date < date.today(), RFI.status != "closed")
    ).count()
    
    # Average response time (only for closed RFIs with response)
    closed_with_response = query.filter(
        and_(RFI.status == "closed", RFI.responded_at.isnot(None))
    ).all()
    
    avg_response_time_days = None
    if closed_with_response:
        total_days = sum(
            (rfi.responded_at - rfi.created_at).days
            for rfi in closed_with_response
        )
        avg_response_time_days = total_days / len(closed_with_response)
    
    return {
        "total_rfis": total_rfis,
        "open_rfis": open_rfis,
        "pending_rfis": pending_rfis,
        "closed_rfis": closed_rfis,
        "overdue_rfis": overdue_rfis,
        "avg_response_time_days": round(avg_response_time_days, 2) if avg_response_time_days else None,
    }


@router.get("/{rfi_id}", response_model=RFISchema)
def get_rfi(
    rfi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get RFI by ID with all details."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )
    return rfi


@router.put("/{rfi_id}", response_model=RFISchema)
async def update_rfi(
    rfi_id: int,
    rfi_data: RFIUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update RFI."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )
    
    old_status = rfi.status
    
    # Verify assigned user exists if being updated
    if rfi_data.assigned_to:
        assignee = db.query(User).filter(User.id == rfi_data.assigned_to).first()
        if not assignee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assigned user not found"
            )
    
    # Update fields
    update_data = rfi_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rfi, field, value)
    
    db.commit()
    db.refresh(rfi)
    
    # Send notification if status changed
    if rfi_data.status and rfi_data.status != old_status:
        # Notify creator
        creator = db.query(User).filter(User.id == rfi.created_by).first()
        if creator:
            background_tasks.add_task(
                send_rfi_status_change_notification,
                to_email=creator.email,
                rfi_number=rfi.rfi_number,
                subject=rfi.subject,
                old_status=old_status,
                new_status=rfi.status,
                changed_by=current_user.full_name
            )
    
    return rfi


@router.delete("/{rfi_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rfi(
    rfi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete RFI."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )
    
    db.delete(rfi)
    db.commit()
    
    return None


@router.post("/{rfi_id}/responses", response_model=RFIResponseSchema, status_code=status.HTTP_201_CREATED)
async def add_rfi_response(
    rfi_id: int,
    response_data: RFIResponseCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a response to an RFI."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )
    
    # Create response
    db_response = RFIResponse(
        rfi_id=rfi_id,
        user_id=current_user.id,
        **response_data.dict()
    )
    
    db.add(db_response)
    
    # If this is an official response, update RFI
    if response_data.is_official_response:
        rfi.response = response_data.response_text
        rfi.responded_by = current_user.id
        rfi.responded_at = datetime.utcnow()
        rfi.status = "pending"  # Change status to pending when official response is added
    
    db.commit()
    db.refresh(db_response)
    
    # Send notification to RFI creator
    creator = db.query(User).filter(User.id == rfi.created_by).first()
    if creator and creator.id != current_user.id:
        background_tasks.add_task(
            send_rfi_response_notification,
            to_email=creator.email,
            rfi_number=rfi.rfi_number,
            subject=rfi.subject,
            responded_by=current_user.full_name,
            response_text=response_data.response_text
        )
    
    return db_response


@router.get("/{rfi_id}/responses", response_model=List[RFIResponseSchema])
def get_rfi_responses(
    rfi_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all responses for an RFI."""
    rfi = db.query(RFI).filter(RFI.id == rfi_id).first()
    if not rfi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="RFI not found"
        )
    
    responses = db.query(RFIResponse).filter(
        RFIResponse.rfi_id == rfi_id
    ).order_by(RFIResponse.created_at.asc()).all()
    
    return responses
