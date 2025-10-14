from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.security import JWTValidator
from app.infrastructure.search_engine import BooleanSearchEngine
from app.services.search_service import SearchService
from app.services.stats_service import StatsService


security = HTTPBearer()

_search_engine: Optional[BooleanSearchEngine] = None


def get_search_engine() -> BooleanSearchEngine:
    """Dependency to get search engine instance."""
    global _search_engine
    if _search_engine is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Search engine not initialized"
        )
    return _search_engine


def set_search_engine(engine: BooleanSearchEngine) -> None:
    """Set the global search engine instance."""
    global _search_engine
    _search_engine = engine


def get_search_service(
    search_engine: BooleanSearchEngine = Depends(get_search_engine)
) -> SearchService:
    """Dependency to get search service."""
    return SearchService(search_engine)


def get_stats_service(
    search_engine: BooleanSearchEngine = Depends(get_search_engine)
) -> StatsService:
    """Dependency to get stats service."""
    return StatsService(search_engine)


async def get_current_user_from_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """Dependency to validate JWT token and get user info."""
    token = credentials.credentials
    
    payload = JWTValidator.decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return payload


async def require_admin_role(
    user: dict = Depends(get_current_user_from_token)
) -> dict:
    """Dependency to require admin role."""
    user_role = user.get("role")
    
    if user_role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return user

