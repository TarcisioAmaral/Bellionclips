"""
Google OAuth Implementation for BellionClips

Implements OAuth 2.0 with PKCE for secure authentication.
Uses Authlib for OAuth client functionality.
"""

import os
import secrets
import hashlib
import base64
from urllib.parse import urlencode
from typing import Optional, Tuple
from fastapi import APIRouter, HTTPException, Request, Response, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from authlib.integrations.httpx_client import AsyncOAuth2Client
import httpx
from dotenv import load_dotenv

from database import get_db
from repositories.user_repository import UserRepository
from auth.jwt import create_access_token, create_refresh_token

load_dotenv()

# Configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
GOOGLE_REDIRECT_URI = os.getenv(
    "GOOGLE_REDIRECT_URI", 
    "http://localhost:8000/api/auth/callback"
)
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

# Google OAuth endpoints
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"

# Cookie configuration
ACCESS_TOKEN_COOKIE = "access_token"
REFRESH_TOKEN_COOKIE = "refresh_token"
COOKIE_SECURE = os.getenv("ENVIRONMENT", "development") == "production"
COOKIE_DOMAIN = os.getenv("COOKIE_DOMAIN", None)

# PKCE state storage (in production, use Redis or database)
# For development, we use in-memory storage
_pkce_store: dict[str, dict] = {}

router = APIRouter(prefix="/api/auth", tags=["authentication"])


def generate_pkce_pair() -> Tuple[str, str]:
    """
    Generate PKCE code verifier and challenge.
    
    Returns:
        Tuple of (code_verifier, code_challenge)
    """
    # Generate 43-128 character verifier (we use 64)
    code_verifier = secrets.token_urlsafe(48)
    
    # Create challenge using S256 method
    digest = hashlib.sha256(code_verifier.encode()).digest()
    code_challenge = base64.urlsafe_b64encode(digest).rstrip(b'=').decode('ascii')
    
    return code_verifier, code_challenge


def generate_state() -> str:
    """Generate secure random state for CSRF protection."""
    return secrets.token_urlsafe(32)


@router.get("/login")
async def login(request: Request):
    """
    Initiate Google OAuth login flow.
    
    Generates PKCE parameters and redirects to Google OAuth consent screen.
    
    Returns:
        RedirectResponse to Google OAuth authorization URL
    """
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=500, 
            detail="Google OAuth not configured. Set GOOGLE_CLIENT_ID."
        )
    
    # Generate PKCE pair and state
    code_verifier, code_challenge = generate_pkce_pair()
    state = generate_state()
    
    # Store PKCE verifier for callback (keyed by state)
    _pkce_store[state] = {
        "code_verifier": code_verifier,
        "redirect_after": request.query_params.get("redirect", FRONTEND_URL)
    }
    
    # Build authorization URL
    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",  # Get refresh token
        "prompt": "consent"  # Always show consent for refresh token
    }
    
    auth_url = f"{GOOGLE_AUTH_URL}?{urlencode(params)}"
    
    return RedirectResponse(url=auth_url)


@router.get("/callback")
async def callback(
    request: Request,
    response: Response,
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Handle Google OAuth callback.
    
    Exchanges authorization code for tokens, fetches user profile,
    creates/updates user in database, and sets JWT cookies.
    
    Args:
        code: Authorization code from Google
        state: State parameter for CSRF verification
        error: Error parameter if user denied access
        
    Returns:
        RedirectResponse to frontend with authentication status
    """
    # Handle errors (user denied, etc.)
    if error:
        error_redirect = f"{FRONTEND_URL}?auth_error={error}"
        return RedirectResponse(url=error_redirect)
    
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")
    
    # Verify state and get PKCE verifier
    if state not in _pkce_store:
        raise HTTPException(status_code=400, detail="Invalid or expired state")
    
    pkce_data = _pkce_store.pop(state)
    code_verifier = pkce_data["code_verifier"]
    redirect_after = pkce_data.get("redirect_after", FRONTEND_URL)
    
    try:
        # Exchange code for tokens
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                GOOGLE_TOKEN_URL,
                data={
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "code": code,
                    "code_verifier": code_verifier,
                    "grant_type": "authorization_code",
                    "redirect_uri": GOOGLE_REDIRECT_URI
                }
            )
            
            if token_response.status_code != 200:
                error_data = token_response.json()
                raise HTTPException(
                    status_code=400, 
                    detail=f"Token exchange failed: {error_data.get('error_description', 'Unknown error')}"
                )
            
            tokens = token_response.json()
            google_access_token = tokens.get("access_token")
            
            # Fetch user profile from Google
            userinfo_response = await client.get(
                GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {google_access_token}"}
            )
            
            if userinfo_response.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to fetch user profile")
            
            userinfo = userinfo_response.json()
    
    except httpx.RequestError as e:
        raise HTTPException(status_code=500, detail=f"OAuth request failed: {str(e)}")
    
    # Extract profile data
    google_id = userinfo.get("sub")
    email = userinfo.get("email")
    name = userinfo.get("name", email.split("@")[0] if email else "User")
    picture_url = userinfo.get("picture")
    
    if not google_id or not email:
        raise HTTPException(status_code=400, detail="Invalid user profile from Google")
    
    # Get or create user in database
    user_repo = UserRepository(db)
    user, is_new = await user_repo.get_or_create_user_by_google_id(
        google_id=google_id,
        email=email,
        name=name,
        picture_url=picture_url
    )
    
    # Create JWT tokens
    access_token = create_access_token(
        user_id=str(user.id),
        email=user.email,
        additional_claims={"name": user.name}
    )
    refresh_token = create_refresh_token(user_id=str(user.id))
    
    # Create redirect response with cookies
    redirect_response = RedirectResponse(
        url=f"{redirect_after}?auth_success=true",
        status_code=302
    )
    
    # Set httpOnly cookies
    cookie_params = {
        "httponly": True,
        "secure": COOKIE_SECURE,
        "samesite": "lax",
        "path": "/"
    }
    if COOKIE_DOMAIN:
        cookie_params["domain"] = COOKIE_DOMAIN
    
    redirect_response.set_cookie(
        key=ACCESS_TOKEN_COOKIE,
        value=access_token,
        max_age=15 * 60,  # 15 minutes
        **cookie_params
    )
    
    redirect_response.set_cookie(
        key=REFRESH_TOKEN_COOKIE,
        value=refresh_token,
        max_age=7 * 24 * 60 * 60,  # 7 days
        **cookie_params
    )
    
    return redirect_response


@router.post("/logout")
async def logout(response: Response):
    """
    Log out user by clearing JWT cookies.
    
    Returns:
        Success message
    """
    response.delete_cookie(
        key=ACCESS_TOKEN_COOKIE,
        path="/",
        secure=COOKIE_SECURE,
        httponly=True
    )
    response.delete_cookie(
        key=REFRESH_TOKEN_COOKIE,
        path="/",
        secure=COOKIE_SECURE,
        httponly=True
    )
    
    return {"message": "Logged out successfully"}


@router.get("/me")
async def get_current_user_info(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current authenticated user's information.
    
    Reads JWT from cookie and returns user profile.
    
    Returns:
        User profile information or 401 if not authenticated
    """
    from auth.jwt import verify_access_token
    
    access_token = request.cookies.get(ACCESS_TOKEN_COOKIE)
    
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    payload = verify_access_token(access_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user_id = payload.get("sub")
    
    user_repo = UserRepository(db)
    user = await user_repo.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return {
        "id": str(user.id),
        "email": user.email,
        "name": user.name,
        "picture_url": user.picture_url,
        "plan_type": user.plan_type,
        "credits_balance": user.credits_balance
    }


@router.post("/refresh")
async def refresh_tokens(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token using refresh token.
    
    Returns:
        New access token or 401 if refresh token is invalid
    """
    from auth.jwt import verify_refresh_token
    
    refresh_token = request.cookies.get(REFRESH_TOKEN_COOKIE)
    
    if not refresh_token:
        raise HTTPException(status_code=401, detail="No refresh token")
    
    payload = verify_refresh_token(refresh_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    
    user_id = payload.get("sub")
    
    user_repo = UserRepository(db)
    user = await user_repo.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Create new access token
    new_access_token = create_access_token(
        user_id=str(user.id),
        email=user.email,
        additional_claims={"name": user.name}
    )
    
    # Set new access token cookie
    cookie_params = {
        "httponly": True,
        "secure": COOKIE_SECURE,
        "samesite": "lax",
        "path": "/"
    }
    if COOKIE_DOMAIN:
        cookie_params["domain"] = COOKIE_DOMAIN
    
    response.set_cookie(
        key=ACCESS_TOKEN_COOKIE,
        value=new_access_token,
        max_age=15 * 60,
        **cookie_params
    )
    
    return {"message": "Token refreshed successfully"}
