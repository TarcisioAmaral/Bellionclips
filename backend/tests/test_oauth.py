"""
OAuth Flow Tests

Tests for Google OAuth endpoints with mocked responses.
"""

import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from fastapi.testclient import TestClient
import os

# Set test environment
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-jwt-testing-32chars"
os.environ["GOOGLE_CLIENT_ID"] = "test-client-id"
os.environ["GOOGLE_CLIENT_SECRET"] = "test-client-secret"


class TestOAuthLogin:
    """Tests for the /api/auth/login endpoint."""
    
    def test_login_redirect_to_google(self):
        """Test that login redirects to Google OAuth."""
        # Import after setting env vars
        from main import app
        
        client = TestClient(app, raise_server_errors=False)
        
        response = client.get("/api/auth/login", follow_redirects=False)
        
        # Should redirect to Google
        assert response.status_code == 307 or response.status_code == 302
        location = response.headers.get("location", "")
        assert "accounts.google.com" in location
        assert "client_id=test-client-id" in location
        assert "code_challenge" in location  # PKCE
        assert "state" in location  # CSRF protection


class TestOAuthCallback:
    """Tests for the /api/auth/callback endpoint."""
    
    def test_callback_without_code_returns_error(self):
        """Test callback without code returns error."""
        from main import app
        
        client = TestClient(app, raise_server_errors=False)
        
        response = client.get("/api/auth/callback")
        
        assert response.status_code == 400
    
    def test_callback_with_error_redirects(self):
        """Test callback with error from Google redirects."""
        from main import app
        
        client = TestClient(app, raise_server_errors=False)
        
        response = client.get(
            "/api/auth/callback?error=access_denied",
            follow_redirects=False
        )
        
        assert response.status_code == 307 or response.status_code == 302
        location = response.headers.get("location", "")
        assert "auth_error=access_denied" in location
    
    def test_callback_with_invalid_state_returns_error(self):
        """Test callback with invalid state returns error."""
        from main import app
        
        client = TestClient(app, raise_server_errors=False)
        
        response = client.get(
            "/api/auth/callback?code=test-code&state=invalid-state"
        )
        
        assert response.status_code == 400
        assert "Invalid or expired state" in response.json()["detail"]


class TestOAuthLogout:
    """Tests for the /api/auth/logout endpoint."""
    
    def test_logout_clears_cookies(self):
        """Test logout clears authentication cookies."""
        from main import app
        
        client = TestClient(app)
        
        response = client.post("/api/auth/logout")
        
        assert response.status_code == 200
        assert response.json()["message"] == "Logged out successfully"


class TestProtectedEndpoints:
    """Tests for protected endpoint access."""
    
    def test_me_without_token_returns_401(self):
        """Test /api/auth/me without token returns 401."""
        from main import app
        
        client = TestClient(app, raise_server_errors=False)
        
        response = client.get("/api/auth/me")
        
        assert response.status_code == 401
    
    def test_me_with_invalid_token_returns_401(self):
        """Test /api/auth/me with invalid token returns 401."""
        from main import app
        
        client = TestClient(app, raise_server_errors=False)
        
        # Set invalid cookie
        client.cookies.set("access_token", "invalid-token")
        
        response = client.get("/api/auth/me")
        
        assert response.status_code == 401


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
