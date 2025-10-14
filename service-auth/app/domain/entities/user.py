from enum import Enum
from datetime import datetime
from typing import Optional


class UserRole(str, Enum):
    """User role enumeration."""
    ADMIN = "admin"
    USER = "user"


class User:
    """User domain entity."""
    
    def __init__(
        self,
        email: str,
        name: str,
        hashed_password: str,
        role: UserRole,
        id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        is_active: bool = True
    ):
        self.id = id
        self.email = email
        self.name = name
        self.hashed_password = hashed_password
        self.role = role
        self.is_active = is_active
        self.created_at = created_at or datetime.utcnow()
    
    def is_admin(self) -> bool:
        """Check if user has admin role."""
        return self.role == UserRole.ADMIN

