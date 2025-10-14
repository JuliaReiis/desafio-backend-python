from fastapi import APIRouter
from app.api.v1.endpoints import search, admin


api_router = APIRouter()

api_router.include_router(search.router, tags=["Search"])
api_router.include_router(admin.router, tags=["Admin"])

