from fastapi import APIRouter

from app.api.v1 import assessment, auth, catalog, mocks, progress, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(catalog.router)
api_router.include_router(assessment.router)
api_router.include_router(progress.router)
api_router.include_router(mocks.router)
