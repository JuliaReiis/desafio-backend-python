import pytest
from unittest.mock import Mock, AsyncMock
from fastapi import HTTPException
from app.services.auth_service import AuthService
from app.domain.entities.user import User, UserRole
from app.core.security import PasswordHasher


@pytest.mark.asyncio
async def test_authenticate_user_success():
    """Test successful user authentication."""
    # Arrange
    mock_repository = Mock()
    hashed_password = PasswordHasher.hash("password123")
    user = User(
        id=1,
        email="test@example.com",
        name="Test User",
        hashed_password=hashed_password,
        role=UserRole.USER
    )
    mock_repository.get_by_email = AsyncMock(return_value=user)
    
    auth_service = AuthService(mock_repository)
    
    # Act
    token = await auth_service.authenticate_user("test@example.com", "password123")
    
    # Assert
    assert token is not None
    assert isinstance(token, str)
    mock_repository.get_by_email.assert_called_once_with("test@example.com")


@pytest.mark.asyncio
async def test_authenticate_user_wrong_password():
    """Test authentication with wrong password."""
    # Arrange
    mock_repository = Mock()
    hashed_password = PasswordHasher.hash("correct_password")
    user = User(
        id=1,
        email="test@example.com",
        name="Test User",
        hashed_password=hashed_password,
        role=UserRole.USER
    )
    mock_repository.get_by_email = AsyncMock(return_value=user)
    
    auth_service = AuthService(mock_repository)
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.authenticate_user("test@example.com", "wrong_password")
    
    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_authenticate_user_not_found():
    """Test authentication with non-existent user."""
    # Arrange
    mock_repository = Mock()
    mock_repository.get_by_email = AsyncMock(return_value=None)
    
    auth_service = AuthService(mock_repository)
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.authenticate_user("notfound@example.com", "password123")
    
    assert exc_info.value.status_code == 401

