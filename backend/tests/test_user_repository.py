"""
User Repository Tests

Tests for user CRUD operations and OAuth integration.
"""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock
import uuid
from datetime import datetime

# Note: These tests require a test database connection
# In production, you would use testcontainers or a dedicated test DB


@pytest.fixture
def mock_session():
    """Create a mock async session for testing."""
    session = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.add = AsyncMock()
    return session


class TestGetOrCreateUserByGoogleId:
    """Tests for the get_or_create_user_by_google_id method."""
    
    @pytest.mark.asyncio
    async def test_creates_new_user_when_not_exists(self, mock_session):
        """Test that a new user is created when google_id doesn't exist."""
        from repositories.user_repository import UserRepository
        from models.db_models import User
        
        # Mock no existing user
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none = lambda: None
        mock_session.execute = AsyncMock(return_value=mock_result)
        
        # Mock the created user
        mock_user = User(
            id=uuid.uuid4(),
            email="newuser@gmail.com",
            name="New User",
            google_id="google-123",
            plan_type="FREE",
            credits_balance=60,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        mock_session.refresh = AsyncMock(side_effect=lambda u: setattr(u, 'id', mock_user.id))
        
        repo = UserRepository(mock_session)
        
        # This will create a new user since none exists
        user, created = await repo.get_or_create_user_by_google_id(
            google_id="google-123",
            email="newuser@gmail.com",
            name="New User",
            picture_url="https://example.com/photo.jpg"
        )
        
        # Verify add was called (new user created)
        assert mock_session.add.called
    
    @pytest.mark.asyncio
    async def test_returns_existing_user(self, mock_session):
        """Test that existing user is returned without creating new one."""
        from repositories.user_repository import UserRepository
        from models.db_models import User
        
        existing_user = User(
            id=uuid.uuid4(),
            email="existing@gmail.com",
            name="Existing User",
            google_id="google-existing",
            plan_type="FREE",
            credits_balance=60,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # First query returns existing user
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none = lambda: existing_user
        mock_session.execute = AsyncMock(return_value=mock_result)
        
        repo = UserRepository(mock_session)
        
        user, created = await repo.get_or_create_user_by_google_id(
            google_id="google-existing",
            email="existing@gmail.com",
            name="Existing User"
        )
        
        assert user == existing_user
        assert created == False


class TestGetUserById:
    """Tests for the get_user_by_id method."""
    
    @pytest.mark.asyncio
    async def test_returns_user_when_found(self, mock_session):
        """Test that user is returned when ID exists."""
        from repositories.user_repository import UserRepository
        from models.db_models import User
        
        test_user = User(
            id=uuid.uuid4(),
            email="test@example.com",
            name="Test User",
            google_id="google-test",
            plan_type="FREE",
            credits_balance=60,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none = lambda: test_user
        mock_session.execute = AsyncMock(return_value=mock_result)
        
        repo = UserRepository(mock_session)
        
        user = await repo.get_user_by_id(str(test_user.id))
        
        assert user == test_user
    
    @pytest.mark.asyncio
    async def test_returns_none_for_invalid_uuid(self, mock_session):
        """Test that None is returned for invalid UUID."""
        from repositories.user_repository import UserRepository
        
        repo = UserRepository(mock_session)
        
        user = await repo.get_user_by_id("not-a-valid-uuid")
        
        assert user is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
