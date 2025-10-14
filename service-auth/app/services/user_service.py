from typing import Optional
from fastapi import HTTPException, status
from app.domain.entities.user import User, UserRole
from app.domain.repositories.user_repository import UserRepository
from app.core.security import PasswordHasher


class UserService:
    """Service for user-related operations."""
    
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
    
    async def create_user(
        self,
        name: str,
        email: str,
        password: str,
        role: UserRole
    ) -> User:
        """Create a new user."""
        if await self.user_repository.exists_by_email(email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        hashed_password = PasswordHasher.hash(password)
        
        user = User(
            name=name,
            email=email,
            hashed_password=hashed_password,
            role=role
        )
        
        return await self.user_repository.create(user)
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user

