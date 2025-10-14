from typing import Optional, Dict, Any
from jose import jwt, JWTError
from app.core.config import settings


class JWTValidator:
    """Handles JWT token validation."""
    
    @staticmethod
    def decode_token(token: str) -> Optional[Dict[str, Any]]:
        """Decode and validate a JWT token."""
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            return payload
        except JWTError:
            return None

