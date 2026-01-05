from sqlmodel import create_engine, Session, SQLModel
from app.core.config import settings

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)


def get_db():
    """Dependency for getting database session."""
    with Session(engine) as session:
        yield session
