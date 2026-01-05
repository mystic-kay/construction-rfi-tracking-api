from fastapi import APIRouter
from app.api.v1 import auth, users, projects, rfis, attachments

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(rfis.router, prefix="/rfis", tags=["rfis"])
api_router.include_router(attachments.router, prefix="/rfis", tags=["attachments"])
