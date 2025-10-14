from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.repositories.user_repository_impl import UserRepositoryImpl
from app.services.user_service import UserService
from app.services.auth_service import AuthService
from app.core.security import JWTHandler
from app.domain.entities.user import User
from app.schemas.token import TokenData


security = HTTPBearer()


def get_user_repository(db: Session = Depends(get_db)) -> UserRepositoryImpl:
    """Dependency to get user repository."""
    return UserRepositoryImpl(db)


def get_user_service(
    user_repository: UserRepositoryImpl = Depends(get_user_repository)
) -> UserService:
    """Dependency to get user service."""
    return UserService(user_repository)


def get_auth_service(
    user_repository: UserRepositoryImpl = Depends(get_user_repository)
) -> AuthService:
    """Dependency to get auth service."""
    return AuthService(user_repository)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user_service: UserService = Depends(get_user_service)
) -> User:
    """Dependency to get current authenticated user."""
    token = credentials.credentials
    
    payload = JWTHandler.decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id: Optional[int] = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await user_service.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user

