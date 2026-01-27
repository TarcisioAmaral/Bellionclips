"""
JWT Token Management Tests

Tests for token creation, verification, and expiration.
"""

import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
import os

# Set test environment before imports
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-jwt-testing-32chars"


def test_create_access_token():
    """Test access token creation with correct claims."""
    from auth.jwt import create_access_token, verify_access_token
    
    token = create_access_token(
        user_id="test-user-123",
        email="test@example.com",
        additional_claims={"name": "Test User"}
    )
    
    assert token is not None
    assert isinstance(token, str)
    
    # Verify the token
    payload = verify_access_token(token)
    
    assert payload is not None
    assert payload["sub"] == "test-user-123"
    assert payload["email"] == "test@example.com"
    assert payload["name"] == "Test User"
    assert payload["type"] == "access"


def test_create_refresh_token():
    """Test refresh token creation."""
    from auth.jwt import create_refresh_token, verify_refresh_token
    
    token = create_refresh_token(user_id="test-user-456")
    
    assert token is not None
    
    # Verify the token
    payload = verify_refresh_token(token)
    
    assert payload is not None
    assert payload["sub"] == "test-user-456"
    assert payload["type"] == "refresh"


def test_verify_invalid_token():
    """Test that invalid tokens return None."""
    from auth.jwt import verify_token
    
    result = verify_token("invalid-token")
    assert result is None


def test_verify_wrong_token_type():
    """Test that verifying access token as refresh returns None."""
    from auth.jwt import create_access_token, verify_refresh_token
    
    access_token = create_access_token(
        user_id="test-user",
        email="test@example.com"
    )
    
    # Try to verify access token as refresh token
    result = verify_refresh_token(access_token)
    assert result is None


def test_token_expiration():
    """Test that token expiration is set correctly."""
    from auth.jwt import create_access_token, get_token_expiration
    
    token = create_access_token(
        user_id="test-user",
        email="test@example.com"
    )
    
    exp = get_token_expiration(token)
    
    assert exp is not None
    # Access token should expire in ~15 minutes
    now = datetime.now(timezone.utc)
    diff = exp - now
    assert timedelta(minutes=14) < diff < timedelta(minutes=16)


def test_get_token_expiration_invalid():
    """Test expiration check on invalid token."""
    from auth.jwt import get_token_expiration
    
    result = get_token_expiration("invalid-token")
    assert result is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
