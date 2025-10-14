from pydantic import BaseModel
from app.domain.entities.user import UserRole


class Token(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for JWT token payload."""
    sub: str
    role: UserRole
    user_id: int

