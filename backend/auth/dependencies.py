"""
Authentication Dependencies for FastAPI

Provides dependency injection for protected routes.
Extracts and verifies JWT tokens from cookies.
"""

from typing import Optional
from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from repositories.user_repository import UserRepository
from auth.jwt import verify_access_token


class CurrentUser:
    """
    Represents the current authenticated user.
    Lightweight object to avoid database queries for every request.
    """
    def __init__(self, id: str, email: str, name: Optional[str] = None):
        self.id = id
        self.email = email
        self.name = name


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> CurrentUser:
    """
    Dependency to get the current authenticated user.
    
    Raises 401 if not authenticated.
    Use this for protected endpoints.
    
    Usage:
        @app.get("/protected")
        async def protected_route(user: CurrentUser = Depends(get_current_user)):
            return {"user_id": user.id}
    """
    access_token = request.cookies.get("access_token")
    
    if not access_token:
        raise HTTPException(
            status_code=401, 
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    payload = verify_access_token(access_token)
    
    if not payload:
        raise HTTPException(
            status_code=401, 
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return CurrentUser(
        id=payload.get("sub"),
        email=payload.get("email"),
        name=payload.get("name")
    )


async def get_optional_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> Optional[CurrentUser]:
    """
    Dependency to optionally get the current user.
    
    Returns None if not authenticated (no error).
    Use this for endpoints that work for both authenticated and anonymous users.
    
    Usage:
        @app.get("/items")
        async def list_items(user: Optional[CurrentUser] = Depends(get_optional_user)):
            if user:
                return {"items": get_user_items(user.id)}
            return {"items": get_public_items()}
    """
    access_token = request.cookies.get("access_token")
    
    if not access_token:
        return None
    
    payload = verify_access_token(access_token)
    
    if not payload:
        return None
    
    return CurrentUser(
        id=payload.get("sub"),
        email=payload.get("email"),
        name=payload.get("name")
    )


async def require_admin(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> CurrentUser:
    """
    Dependency to require admin privileges.
    
    Raises 403 if user is not an admin.
    
    Note: Admin checking logic should be implemented based on
    your business requirements (e.g., check plan_type, email domain, etc.)
    """
    user_repo = UserRepository(db)
    db_user = await user_repo.get_user_by_id(user.id)
    
    if not db_user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Example admin check - customize based on requirements
    # Could check for specific email domain, plan type, or admin flag
    # For now, checking for ADMIN plan type
    if db_user.plan_type != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    return user
