# FastAPI Development Guide: A to Z
### Building Production-Ready APIs with FastAPI, SQLModel, and PostgreSQL

**Version:** 1.0
**Last Updated:** January 2026
**Author:** Learning Guide for RFI Tracking API

---

## Table of Contents

1. [Understanding the Problem](#phase-1-understanding-the-problem)
2. [Planning & Requirements](#phase-2-planning--requirements)
3. [Environment Setup](#phase-3-environment-setup)
4. [Database Setup](#phase-4-database-setup)
5. [Creating Models](#phase-5-creating-models)
6. [Database Migrations](#phase-6-database-migrations)
7. [Authentication & Security](#phase-7-authentication--security)
8. [Building API Endpoints](#phase-8-building-api-endpoints)
9. [Advanced Features](#phase-9-advanced-features)
10. [Testing](#phase-10-testing)
11. [Deployment](#phase-11-deployment)
12. [Monitoring & Maintenance](#phase-12-monitoring--maintenance)

---

## PHASE 1: Understanding the Problem

### What Are We Building?

An **RFI (Request for Information) Tracking System** for construction projects.

### Real-World Scenario

```
Contractor sees unclear building plans
    ↓
Submits RFI: "Drawing shows W12x26 beam, spec says W14x30. Which is correct?"
    ↓
Engineer receives and responds with clarification
    ↓
Status tracked (open → pending → closed)
    ↓
Project continues with correct information
```

### Key Stakeholders

- **Contractors**: Submit questions, attach photos
- **Engineers**: Answer RFIs, provide clarification
- **Project Managers**: Track status, monitor impacts
- **Admins**: Manage users and permissions

---

## PHASE 2: Planning & Requirements

### User Stories

```
As a contractor, I want to:
✓ Create RFIs with detailed questions
✓ Attach photos and documents
✓ Track status (open/pending/closed)
✓ See who's assigned to answer
✓ View response history

As an engineer, I want to:
✓ See RFIs assigned to me
✓ Respond with detailed answers
✓ Mark cost/schedule impacts
✓ Upload reference documents

As a project manager, I want to:
✓ View all RFIs for my projects
✓ Filter by status, priority, date
✓ See metrics (average response time)
✓ Export reports
```

### Data Model Design

```
┌─────────────┐
│   Users     │
├─────────────┤
│ id          │
│ email       │◄──┐
│ password    │   │
│ role        │   │
│ name        │   │
└─────────────┘   │
                  │
┌─────────────┐   │
│  Projects   │   │
├─────────────┤   │
│ id          │   │
│ name        │   │
│ number      │   │
│ location    │   │
└─────────────┘   │
       ▲          │
       │          │
┌─────────────┐   │
│    RFIs     │   │
├─────────────┤   │
│ id          │   │
│ rfi_number  │   │
│ subject     │   │
│ question    │   │
│ status      │   │
│ priority    │   │
│ project_id  ├───┘
│ created_by  ├───────┐
│ assigned_to │       │
└─────────────┘       │
                      │
                      ▼
              ┌─────────────┐
              │ Attachments │
              ├─────────────┤
              │ id          │
              │ filename    │
              │ file_path   │
              │ rfi_id      │
              └─────────────┘
```

---

## PHASE 3: Environment Setup

### Step 1: Create Project Directory

```bash
mkdir rfi-tracking-api
cd rfi-tracking-api
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

**Why?** Isolates project dependencies from system Python.

### Step 3: Create requirements.txt

```txt
# Core Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0

# Database
sqlmodel==0.0.31
psycopg2-binary==2.9.9
alembic==1.13.1

# Authentication & Security
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.1.2

# Validation
pydantic==2.12.5
pydantic[email]==2.12.5
pydantic-settings==2.1.0

# Utilities
python-dotenv==1.0.0
python-multipart==0.0.6
aiofiles==23.2.1

# Email (optional)
aiosmtplib==3.0.1
jinja2==3.1.3

# Testing
pytest==7.4.4
pytest-asyncio==0.23.3
httpx==0.26.0
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Project Structure

```
rfi-tracking-api/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app entry point
│   ├── database.py              # Database connection
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py            # Settings & environment variables
│   │   └── security.py          # Password hashing, JWT tokens
│   │
│   ├── models/                  # Database models (SQLModel with table=True)
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── rfi.py
│   │   └── attachment.py
│   │
│   ├── schemas/                 # Extra schemas (if needed)
│   │   ├── __init__.py
│   │   └── auth.py
│   │
│   └── api/
│       ├── __init__.py
│       ├── deps.py              # Dependency injection functions
│       └── v1/                  # API version 1
│           ├── __init__.py
│           ├── auth.py          # Authentication endpoints
│           ├── users.py         # User CRUD
│           ├── projects.py      # Project CRUD
│           ├── rfis.py          # RFI CRUD
│           └── attachments.py   # File upload/download
│
├── alembic/                     # Database migrations
│   ├── versions/
│   └── env.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_rfis.py
│
├── uploads/                     # File uploads directory
├── .env                         # Environment variables (DO NOT COMMIT)
├── .env.example                 # Template for .env
├── .gitignore
├── alembic.ini
├── requirements.txt
├── README.md
└── DEVELOPMENT_GUIDE.md         # This file!
```

---

## PHASE 4: Database Setup

### Step 1: Install PostgreSQL

**On Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo service postgresql start
```

**On macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**On Windows:**
Download from https://www.postgresql.org/download/windows/

### Step 2: Create Database and User

```bash
# Switch to postgres user
sudo -u postgres psql

# In PostgreSQL shell:
CREATE USER kenneth WITH PASSWORD 'your_password';
CREATE DATABASE rfi_tracking_db OWNER kenneth;
GRANT ALL PRIVILEGES ON DATABASE rfi_tracking_db TO kenneth;
\q
```

### Step 3: Create .env File

```bash
cp .env.example .env
```

**Edit `.env`:**
```env
# Database
DATABASE_URL=postgresql://kenneth:your_password@localhost:5432/rfi_tracking_db

# Security (generate with: python -c "import secrets; print(secrets.token_urlsafe(32))")
SECRET_KEY=your-super-secret-key-here-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]

# Email Configuration (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com

# File Upload
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=10485760  # 10MB in bytes

# Application
PROJECT_NAME=RFI Tracking API
VERSION=1.0.0
API_V1_PREFIX=/api/v1
DEBUG=True
```

### Step 4: Configure Database Connection

**File: `app/core/config.py`**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    # Application
    PROJECT_NAME: str = "RFI Tracking API"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True

    class Config:
        env_file = ".env"

settings = Settings()
```

**File: `app/database.py`**
```python
from sqlmodel import create_engine, Session, SQLModel
from app.core.config import settings

# Create database engine (connection pool)
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,      # Check connections are alive
    pool_size=10,            # Max 10 concurrent connections
    max_overflow=20,         # Allow 20 more if pool exhausted
)

def get_db():
    """
    Dependency for getting database session.
    Use in FastAPI endpoints with: db: Session = Depends(get_db)
    """
    with Session(engine) as session:
        yield session
```

**Understanding the code:**
- `engine` = Database connection pool (reuses connections for efficiency)
- `pool_pre_ping=True` = Checks if connection is alive before using
- `get_db()` = Generator function that yields a session and auto-closes it

---

## PHASE 5: Creating Models

### Understanding SQLModel Pattern

```python
# Traditional approach (OLD - deprecated)
# models/user.py - SQLAlchemy model
# schemas/user.py - Pydantic model
# = Duplicate code!

# Modern approach with SQLModel (NEW)
# models/user.py contains BOTH:
#   - Database table (with table=True)
#   - API request/response models
# = No duplication!
```

### The Pattern

```python
UserBase            → Shared fields (email, name, role)
    ↓ inherits
User (table=True)   → Database table (+ id, password, timestamps)
    ↓ uses
UserPublic          → API response (inherits UserBase + public fields)
UserCreate          → API request for creation (inherits UserBase + password)
UserUpdate          → API request for updates (all fields optional)
UserMinimal         → Lightweight for lists/dropdowns
```

### Complete User Model Example

**File: `app/models/user.py`**
```python
from sqlmodel import Field, SQLModel, Relationship
from pydantic import EmailStr
from typing import TYPE_CHECKING, Optional
from datetime import datetime

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.rfi import RFI, RFIResponse
    from app.models.attachment import Attachment


# Base model - shared fields across all user models
class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    full_name: str = Field(max_length=255)
    role: str = Field(default="contractor", max_length=50)


# Database table model (table=True creates actual table)
class User(UserBase, table=True):
    __tablename__ = "users"

    # Primary key
    id: int | None = Field(default=None, primary_key=True)

    # Password (never expose in API responses)
    hashed_password: str = Field(max_length=255)

    # Additional fields
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships (must use Optional for SQLAlchemy compatibility)
    created_projects: list["Project"] = Relationship(
        back_populates="creator",
        sa_relationship_kwargs={"foreign_keys": "Project.created_by"}
    )
    created_rfis: list["RFI"] = Relationship(
        back_populates="creator",
        sa_relationship_kwargs={"foreign_keys": "RFI.created_by"}
    )
    assigned_rfis: list["RFI"] = Relationship(
        back_populates="assignee",
        sa_relationship_kwargs={"foreign_keys": "RFI.assigned_to"}
    )


# API request model for creating users
class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=100)


# API request model for updating users
class UserUpdate(SQLModel):
    email: EmailStr | None = None
    full_name: str | None = None
    role: str | None = None
    is_active: bool | None = None
    password: str | None = Field(None, min_length=8, max_length=100)


# API response model (what users see - NO password!)
class UserPublic(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


# Minimal model for lists/dropdowns (lightweight)
class UserMinimal(SQLModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
```

### Understanding Type Annotations

```python
# Modern Python 3.10+ syntax
name: str                    # Required string, no default
name: str = "default"        # Required string with default value
name: str | None = None      # Optional string (can be None)

# Field validations
email: EmailStr = Field(     # Special email type with validation
    unique=True,             # Must be unique in database
    index=True,              # Create database index for faster queries
    max_length=255           # Maximum length
)

password: str = Field(
    min_length=8,            # Minimum 8 characters
    max_length=100           # Maximum 100 characters
)

# Foreign keys
project_id: int = Field(
    foreign_key="projects.id"  # References projects.id column
)

# Relationships (joins)
creator: Optional["User"] = Relationship(
    back_populates="created_rfis",           # Name of reverse relationship
    sa_relationship_kwargs={                 # SQLAlchemy-specific options
        "foreign_keys": "[RFI.created_by]"   # Which FK to use
    }
)
```

### Project Model Example

**File: `app/models/project.py`**
```python
from sqlmodel import Field, SQLModel, Relationship
from typing import TYPE_CHECKING, Optional
from datetime import date, datetime

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.rfi import RFI


class ProjectBase(SQLModel):
    name: str = Field(min_length=1, max_length=255)
    project_number: str = Field(unique=True, index=True, min_length=1, max_length=100)
    description: str | None = None
    location: str | None = Field(None, max_length=255)
    start_date: date | None = None
    end_date: date | None = None


class Project(ProjectBase, table=True):
    __tablename__ = "projects"

    id: int | None = Field(default=None, primary_key=True)
    created_by: int | None = Field(default=None, foreign_key="users.id")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    creator: Optional["User"] = Relationship(
        back_populates="created_projects",
        sa_relationship_kwargs={"foreign_keys": "[Project.created_by]"}
    )
    rfis: list["RFI"] = Relationship(
        back_populates="project",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(SQLModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    project_number: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = None
    location: str | None = Field(None, max_length=255)
    start_date: date | None = None
    end_date: date | None = None
    is_active: bool | None = None


class ProjectPublic(ProjectBase):
    id: int
    created_by: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ProjectMinimal(SQLModel):
    id: int
    name: str
    project_number: str
    location: str | None = None
```

---

## PHASE 6: Database Migrations

### What Are Migrations?

Migrations = Version control for your database schema

```
Initial schema (v1)
    ↓
Add column (v2)
    ↓
Add table (v3)
    ↓
Modify constraint (v4)
```

Each change is tracked and can be applied/rolled back.

### Step 1: Initialize Alembic

```bash
alembic init alembic
```

This creates:
```
alembic/
├── env.py              # Migration environment config
├── script.py.mako      # Template for new migrations
└── versions/           # Migration files go here
```

### Step 2: Configure Alembic

**File: `alembic/env.py`**

Find and update these sections:

```python
# Add at the top
from app.database import engine
from sqlmodel import SQLModel

# Import ALL models so Alembic can detect them
from app.models.user import User
from app.models.project import Project
from app.models.rfi import RFI, RFIResponse
from app.models.attachment import Attachment

# Find this line and update:
target_metadata = SQLModel.metadata  # Changed from None
```

**File: `alembic.ini`**

Update the database URL:
```ini
sqlalchemy.url = postgresql://kenneth:your_password@localhost:5432/rfi_tracking_db
```

### Step 3: Create Migration Template

**File: `alembic/script.py.mako`**
```python
"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
```

### Step 4: Generate Initial Migration

```bash
# Auto-generate migration from models
alembic revision --autogenerate -m "Initial migration"

# This creates: alembic/versions/XXXX_initial_migration.py
```

### Step 5: Review Migration

**File: `alembic/versions/XXXX_initial_migration.py`**
```python
def upgrade() -> None:
    # ### commands auto generated by Alembic ###
    op.create_table('users',
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    # ... more tables ...
```

### Step 6: Apply Migration

```bash
# Apply migration to database
alembic upgrade head

# Check current version
alembic current

# See migration history
alembic history
```

### Migration Commands Reference

```bash
# Create new migration
alembic revision --autogenerate -m "Add new column"

# Apply migrations
alembic upgrade head           # Apply all
alembic upgrade +1             # Apply next one
alembic upgrade abc123         # Apply to specific revision

# Rollback migrations
alembic downgrade -1           # Rollback last one
alembic downgrade abc123       # Rollback to specific revision
alembic downgrade base         # Rollback all

# Show info
alembic current                # Current version
alembic history                # All migrations
alembic show abc123            # Show specific migration
```

---

## PHASE 7: Authentication & Security

### Understanding Authentication Flow

```
1. User sends email + password
    ↓
2. Server hashes password with bcrypt
    ↓
3. Compare with stored hash
    ↓
4. If match, create JWT token
    ↓
5. Return token to user
    ↓
6. User includes token in future requests
    ↓
7. Server validates token
    ↓
8. Server identifies user from token
```

### Step 1: Password Hashing

**File: `app/core/security.py`**
```python
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from app.core.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    """
    Hash a plain password.

    Example:
        >>> get_password_hash("mypassword")
        '$2b$12$KIX...'  # Long hash string
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hash.

    Example:
        >>> verify_password("mypassword", "$2b$12$KIX...")
        True
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token.

    Args:
        data: Dictionary to encode (e.g., {"sub": "user@example.com"})
        expires_delta: How long token is valid (default: 30 minutes)

    Returns:
        JWT token string

    Example:
        >>> from datetime import timedelta
        >>> token = create_access_token(
        ...     data={"sub": "user@example.com"},
        ...     expires_delta=timedelta(minutes=30)
        ... )
        >>> token
        'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...'
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_jwt


def decode_access_token(token: str) -> dict | None:
    """
    Decode and verify a JWT token.

    Args:
        token: JWT token string

    Returns:
        Decoded payload dict or None if invalid

    Example:
        >>> decode_access_token("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...")
        {'sub': 'user@example.com', 'exp': 1234567890}
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None
```

### Step 2: Authentication Dependencies

**File: `app/api/deps.py`**
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from app.database import get_db
from app.core.security import decode_access_token
from app.models.user import User

# Security scheme for extracting Bearer token
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Get current authenticated user from JWT token.

    Usage in endpoints:
        @router.get("/protected")
        def protected_route(user: User = Depends(get_current_user)):
            return {"user": user.email}

    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials

    # Decode token
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract email from token
    email: str = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Find user in database
    statement = select(User).where(User.email == email)
    user = db.exec(statement).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )

    return user


async def require_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Require admin role.

    Usage:
        @router.delete("/users/{user_id}")
        def delete_user(user_id: int, admin: User = Depends(require_admin)):
            # Only admins can access this
            ...
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user


async def require_project_manager_or_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """Require project manager or admin role."""
    if current_user.role not in ["admin", "project_manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user
```

---

## PHASE 8: Building API Endpoints

### Understanding FastAPI Routing

```python
@router.post("/register")           # HTTP Method + Path
def register(                       # Function name
    user_data: UserCreate,          # Request body (auto-validated)
    db: Session = Depends(get_db)   # Dependency injection
) -> UserPublic:                    # Return type
    # Function body
    return user
```

### Step 1: Authentication Endpoints

**File: `app/schemas/auth.py`**
```python
from pydantic import BaseModel

class LoginRequest(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
```

**File: `app/api/v1/auth.py`**
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from datetime import timedelta
from app.database import get_db
from app.schemas.auth import Token, LoginRequest
from app.models.user import User, UserCreate, UserPublic
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token
)
from app.core.config import settings
from app.api.deps import get_current_user

router = APIRouter()


@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.

    Request body:
        {
            "email": "user@example.com",
            "password": "securepass123",
            "full_name": "John Doe",
            "role": "contractor"
        }

    Response:
        {
            "email": "user@example.com",
            "full_name": "John Doe",
            "role": "contractor",
            "id": 1,
            "is_active": true,
            "created_at": "2026-01-05T08:00:00"
        }
    """
    # 1. Check if user already exists
    statement = select(User).where(User.email == user_data.email)
    existing_user = db.exec(statement).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # 2. Hash the password
    hashed_password = get_password_hash(user_data.password)

    # 3. Create user in database
    db_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        role=user_data.role,
    )

    db.add(db_user)       # Add to session (not saved yet)
    db.commit()           # Save to database
    db.refresh(db_user)   # Refresh to get auto-generated fields (id, created_at)

    return db_user


@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    Login and get access token.

    Request body:
        {
            "email": "user@example.com",
            "password": "securepass123"
        }

    Response:
        {
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "token_type": "bearer"
        }

    Use token in subsequent requests:
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    """
    # 1. Find user by email
    statement = select(User).where(User.email == login_data.email)
    user = db.exec(statement).first()

    # 2. Verify password
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )

    # 4. Create JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserPublic)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current user information.

    Requires authentication (Bearer token in Authorization header).

    Response:
        {
            "email": "user@example.com",
            "full_name": "John Doe",
            "role": "contractor",
            "id": 1,
            "is_active": true,
            "created_at": "2026-01-05T08:00:00"
        }
    """
    return current_user
```

### Step 2: CRUD Endpoints

**File: `app/api/v1/projects.py`**
```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from app.database import get_db
from app.models.project import Project, ProjectCreate, ProjectUpdate, ProjectPublic
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter()


@router.post("/", response_model=ProjectPublic, status_code=201)
def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new project."""
    project = Project(
        **project_data.model_dump(),
        created_by=current_user.id
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return project


@router.get("/", response_model=list[ProjectPublic])
def list_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all projects with pagination."""
    statement = select(Project).offset(skip).limit(limit)
    projects = db.exec(statement).all()
    return projects


@router.get("/{project_id}", response_model=ProjectPublic)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a specific project by ID."""
    project = db.get(Project, project_id)

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@router.put("/{project_id}", response_model=ProjectPublic)
def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a project."""
    project = db.get(Project, project_id)

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Update only provided fields
    update_data = project_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(project, key, value)

    db.add(project)
    db.commit()
    db.refresh(project)

    return project


@router.delete("/{project_id}", status_code=204)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a project."""
    project = db.get(Project, project_id)

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    db.delete(project)
    db.commit()

    return None
```

### Step 3: Wire Up Routers

**File: `app/api/v1/__init__.py`**
```python
from fastapi import APIRouter
from app.api.v1 import auth, users, projects, rfis, attachments

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(rfis.router, prefix="/rfis", tags=["rfis"])
api_router.include_router(attachments.router, prefix="/attachments", tags=["attachments"])
```

**File: `app/main.py`**
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from app.core.config import settings
from app.database import engine
from app.api.v1 import api_router
import logging

# Import all models to ensure they are registered
from app.models.user import User
from app.models.project import Project
from app.models.rfi import RFI, RFIResponse
from app.models.attachment import Attachment

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
SQLModel.metadata.create_all(engine)

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy", "version": settings.VERSION}

# Include API router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
```

---

## PHASE 9: Advanced Features

### File Uploads

**File: `app/api/v1/attachments.py`**
```python
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlmodel import Session
from pathlib import Path
import uuid
from app.database import get_db
from app.models.attachment import Attachment, AttachmentPublic
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter()

UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/rfis/{rfi_id}/attachments", response_model=AttachmentPublic)
async def upload_attachment(
    rfi_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a file attachment to an RFI."""

    # Generate unique filename
    file_ext = Path(file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOAD_DIR / unique_filename

    # Save file to disk
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Create database record
    attachment = Attachment(
        rfi_id=rfi_id,
        filename=unique_filename,
        original_filename=file.filename,
        file_path=str(file_path),
        file_size=len(content),
        mime_type=file.content_type,
        uploaded_by=current_user.id
    )

    db.add(attachment)
    db.commit()
    db.refresh(attachment)

    return attachment


@router.get("/attachments/{attachment_id}/download")
async def download_attachment(
    attachment_id: int,
    db: Session = Depends(get_db)
):
    """Download an attachment file."""
    attachment = db.get(Attachment, attachment_id)

    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")

    file_path = Path(attachment.file_path)

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")

    return FileResponse(
        path=file_path,
        filename=attachment.original_filename,
        media_type=attachment.mime_type
    )
```

### Filtering & Search

```python
from sqlmodel import col

@router.get("/rfis/search", response_model=list[RFIPublic])
def search_rfis(
    q: str | None = None,                    # Search query
    status: str | None = None,               # Filter by status
    priority: str | None = None,             # Filter by priority
    project_id: int | None = None,           # Filter by project
    assigned_to: int | None = None,          # Filter by assignee
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Search and filter RFIs.

    Examples:
        /rfis/search?q=beam&status=open
        /rfis/search?project_id=1&priority=high
        /rfis/search?assigned_to=2
    """
    statement = select(RFI)

    # Text search in subject and question
    if q:
        statement = statement.where(
            col(RFI.subject).contains(q) | col(RFI.question).contains(q)
        )

    # Apply filters
    if status:
        statement = statement.where(RFI.status == status)

    if priority:
        statement = statement.where(RFI.priority == priority)

    if project_id:
        statement = statement.where(RFI.project_id == project_id)

    if assigned_to:
        statement = statement.where(RFI.assigned_to == assigned_to)

    # Pagination
    statement = statement.offset(skip).limit(limit)

    rfis = db.exec(statement).all()
    return rfis
```

---

## PHASE 10: Testing

### Test Structure

```
tests/
├── conftest.py          # Shared fixtures
├── test_auth.py         # Auth endpoint tests
├── test_projects.py     # Project CRUD tests
└── test_rfis.py         # RFI tests
```

### Setting Up Tests

**File: `tests/conftest.py`**
```python
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, SQLModel
from sqlmodel.pool import StaticPool
from app.main import app
from app.database import get_db


@pytest.fixture(name="session")
def session_fixture():
    """Create a test database session."""
    # Use in-memory SQLite for tests
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    """Create a test client with overridden database."""
    def get_session_override():
        return session

    app.dependency_overrides[get_db] = get_session_override

    client = TestClient(app)
    yield client

    app.dependency_overrides.clear()
```

### Writing Tests

**File: `tests/test_auth.py`**
```python
from fastapi.testclient import TestClient


def test_register_user(client: TestClient):
    """Test user registration."""
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User",
        "role": "contractor"
    })

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert "id" in data
    assert "hashed_password" not in data  # Should not expose password!


def test_register_duplicate_email(client: TestClient):
    """Test registering with duplicate email fails."""
    # Register first user
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User",
        "role": "contractor"
    })

    # Try to register with same email
    response = client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "different123",
        "full_name": "Another User",
        "role": "engineer"
    })

    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_login_success(client: TestClient):
    """Test successful login."""
    # Register user
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User",
        "role": "contractor"
    })

    # Login
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "password123"
    })

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client: TestClient):
    """Test login with wrong password fails."""
    # Register user
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User",
        "role": "contractor"
    })

    # Try to login with wrong password
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })

    assert response.status_code == 401


def test_get_current_user(client: TestClient):
    """Test getting current user info."""
    # Register
    client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User",
        "role": "contractor"
    })

    # Login
    login_response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    token = login_response.json()["access_token"]

    # Get user info
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
```

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py

# Run specific test
pytest tests/test_auth.py::test_login_success

# Run with coverage
pytest --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

---

## PHASE 11: Deployment

### Preparing for Production

**1. Update `.env` for production:**
```env
DEBUG=False
SECRET_KEY=<generate-strong-random-key>
DATABASE_URL=postgresql://user:password@prod-db-host:5432/rfi_db
```

**2. Create `Dockerfile`:**
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create uploads directory
RUN mkdir -p /app/uploads

# Run migrations and start server
CMD alembic upgrade head && \
    gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

**3. Create `docker-compose.yml`:**
```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: rfi_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: rfi_tracking_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U rfi_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://rfi_user:${DB_PASSWORD}@db:5432/rfi_tracking_db
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - ./uploads:/app/uploads

volumes:
  postgres_data:
```

**4. Deploy:**
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop
docker-compose down
```

---

## PHASE 12: Monitoring & Maintenance

### Logging

```python
import logging

logger = logging.getLogger(__name__)

@router.post("/rfis/")
def create_rfi(...):
    try:
        # ... create RFI ...
        logger.info(f"RFI created: {rfi.rfi_number} by user {current_user.id}")
        return rfi
    except Exception as e:
        logger.error(f"Failed to create RFI: {str(e)}", exc_info=True)
        raise
```

### Health Checks

```python
from sqlmodel import text

@app.get("/health/db")
def health_check_db(db: Session = Depends(get_db)):
    """Check database connection."""
    try:
        db.exec(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": str(e)}
```

---

## Key Concepts Summary

### The Request Flow

```
1. Client sends HTTP request
    ↓
2. FastAPI receives and validates against Pydantic model
    ↓
3. Dependencies are resolved (get_db, get_current_user)
    ↓
4. Your endpoint function runs
    ↓
5. SQLModel queries database (ORM translates to SQL)
    ↓
6. Database returns results
    ↓
7. SQLModel converts to Python objects
    ↓
8. FastAPI serializes response using response_model
    ↓
9. Client receives JSON response
```

### Architecture Layers

```
┌─────────────────────────────────────┐
│   Client (Browser/Mobile App)      │
└─────────────┬───────────────────────┘
              │ HTTP/JSON
┌─────────────▼───────────────────────┐
│   FastAPI (API Layer)               │
│   - Routes                          │
│   - Validation (Pydantic)           │
│   - Authentication                  │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│   Business Logic Layer              │
│   - Your endpoint functions         │
│   - Dependencies                    │
└─────────────┬───────────────────────┘
              │
┌─────────────▼───────────────────────┐
│   Data Access Layer (SQLModel)      │
│   - ORM Models                      │
│   - Queries                         │
└─────────────┬───────────────────────┘
              │ SQL
┌─────────────▼───────────────────────┐
│   Database (PostgreSQL)             │
└─────────────────────────────────────┘
```

---

## Best Practices Checklist

### Security
- ✅ Never commit `.env` file
- ✅ Use environment variables for secrets
- ✅ Hash passwords with bcrypt
- ✅ Use JWT tokens for authentication
- ✅ Validate all inputs with Pydantic
- ✅ Implement role-based access control
- ✅ Use HTTPS in production
- ✅ Rate limit API endpoints

### Code Quality
- ✅ Type hints everywhere
- ✅ Docstrings for all functions
- ✅ Consistent naming conventions
- ✅ Separate concerns (models, routes, logic)
- ✅ DRY (Don't Repeat Yourself)
- ✅ Write tests for critical paths

### Database
- ✅ Use migrations for schema changes
- ✅ Index frequently queried columns
- ✅ Use foreign keys for relationships
- ✅ Implement soft deletes when needed
- ✅ Regular backups

### API Design
- ✅ RESTful endpoints
- ✅ Proper HTTP status codes
- ✅ Pagination for list endpoints
- ✅ Filtering and search capabilities
- ✅ API versioning (/api/v1/)
- ✅ Clear error messages
- ✅ Comprehensive documentation

---

## Common Patterns & Solutions

### Pattern: Soft Delete

```python
class Project(ProjectBase, table=True):
    is_deleted: bool = Field(default=False)
    deleted_at: datetime | None = None

@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    project.is_deleted = True
    project.deleted_at = datetime.utcnow()
    db.commit()
```

### Pattern: Audit Trail

```python
class AuditLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int
    action: str  # "create", "update", "delete"
    resource_type: str  # "rfi", "project"
    resource_id: int
    changes: str  # JSON string of changes
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

### Pattern: Background Tasks

```python
from fastapi import BackgroundTasks

def send_email_notification(email: str, message: str):
    # Send email (slow operation)
    pass

@router.post("/rfis/")
def create_rfi(
    rfi_data: RFICreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    rfi = RFI(**rfi_data.model_dump())
    db.add(rfi)
    db.commit()

    # Send email in background (doesn't block response)
    background_tasks.add_task(
        send_email_notification,
        email=rfi.assignee.email,
        message=f"New RFI assigned: {rfi.subject}"
    )

    return rfi
```

---

## Troubleshooting

### Common Issues

**1. Import errors:**
```
Solution: Make sure all __init__.py files exist in packages
```

**2. Database connection errors:**
```bash
# Check PostgreSQL is running
sudo service postgresql status

# Check connection string in .env
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

**3. Migration errors:**
```bash
# Reset migrations (DESTRUCTIVE - only in development!)
alembic downgrade base
alembic upgrade head

# Or recreate migration
rm alembic/versions/*.py
alembic revision --autogenerate -m "Initial"
alembic upgrade head
```

**4. Token validation errors:**
```
Solution: Check SECRET_KEY is same across all instances
Solution: Check token hasn't expired
Solution: Check Authorization header format: "Bearer <token>"
```

---

## Next Steps & Advanced Topics

### Recommended Learning Path

1. ✅ **You've completed:** Basic CRUD API with auth
2. 📚 **Next:** Add real-time features (WebSockets)
3. 📚 **Then:** Background job processing (Celery)
4. 📚 **Then:** Caching layer (Redis)
5. 📚 **Then:** API rate limiting
6. 📚 **Then:** Monitoring (Sentry, DataDog)
7. 📚 **Then:** CI/CD pipeline (GitHub Actions)
8. 📚 **Then:** Load testing & optimization

### Resources

- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **SQLModel Docs:** https://sqlmodel.tiangolo.com/
- **Pydantic Docs:** https://docs.pydantic.dev/
- **PostgreSQL Tutorial:** https://www.postgresqltutorial.com/
- **Python Type Hints:** https://docs.python.org/3/library/typing.html

---

## Glossary

**API (Application Programming Interface):** Interface that allows applications to communicate

**CRUD:** Create, Read, Update, Delete - basic database operations

**JWT (JSON Web Token):** Secure way to transmit information between parties as a JSON object

**ORM (Object-Relational Mapping):** Converts between database tables and Python objects

**Pydantic:** Data validation library using Python type annotations

**REST (Representational State Transfer):** Architectural style for APIs using HTTP

**SQLModel:** Library combining SQLAlchemy and Pydantic for type-safe database models

**Migration:** Versioned change to database schema

**Dependency Injection:** Pattern where dependencies are provided to functions automatically

**Schema:** Structure/shape of data (what fields exist and their types)

---
