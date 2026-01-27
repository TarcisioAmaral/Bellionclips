"""
JWT Token Management for BellionClips

Provides RS256-based JWT token creation and verification.
Uses asymmetric keys for enhanced security.
"""

import os
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from dotenv import load_dotenv

load_dotenv()

# JWT Configuration
ALGORITHM = "RS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7

# RSA Key pair - should be configured via environment variables
# In production, use proper key management (e.g., AWS Secrets Manager)
JWT_PRIVATE_KEY = os.getenv("JWT_PRIVATE_KEY", "")
JWT_PUBLIC_KEY = os.getenv("JWT_PUBLIC_KEY", "")

# Fallback to HS256 if RSA keys not configured (development only)
_USE_SYMMETRIC = not JWT_PRIVATE_KEY or not JWT_PUBLIC_KEY
if _USE_SYMMETRIC:
    ALGORITHM = "HS256"
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret-key-change-in-production")


def create_access_token(
    user_id: str,
    email: str,
    additional_claims: Optional[dict] = None
) -> str:
    """
    Create a short-lived access token for API authentication.
    
    Args:
        user_id: User's UUID as string
        email: User's email address
        additional_claims: Optional extra claims to include
        
    Returns:
        Encoded JWT access token
    """
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    payload = {
        "sub": user_id,
        "email": email,
        "type": "access",
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    
    if additional_claims:
        payload.update(additional_claims)
    
    if _USE_SYMMETRIC:
        return jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)
    else:
        return jwt.encode(payload, JWT_PRIVATE_KEY, algorithm=ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    """
    Create a long-lived refresh token for obtaining new access tokens.
    
    Args:
        user_id: User's UUID as string
        
    Returns:
        Encoded JWT refresh token
    """
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    payload = {
        "sub": user_id,
        "type": "refresh",
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    
    if _USE_SYMMETRIC:
        return jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)
    else:
        return jwt.encode(payload, JWT_PRIVATE_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: Encoded JWT token
        
    Returns:
        Decoded payload if valid, None otherwise
    """
    try:
        if _USE_SYMMETRIC:
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
        else:
            payload = jwt.decode(token, JWT_PUBLIC_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def verify_access_token(token: str) -> Optional[dict]:
    """
    Verify an access token and ensure it's the correct type.
    
    Args:
        token: Encoded JWT access token
        
    Returns:
        Decoded payload if valid access token, None otherwise
    """
    payload = verify_token(token)
    if payload and payload.get("type") == "access":
        return payload
    return None


def verify_refresh_token(token: str) -> Optional[dict]:
    """
    Verify a refresh token and ensure it's the correct type.
    
    Args:
        token: Encoded JWT refresh token
        
    Returns:
        Decoded payload if valid refresh token, None otherwise
    """
    payload = verify_token(token)
    if payload and payload.get("type") == "refresh":
        return payload
    return None


def get_token_expiration(token: str) -> Optional[datetime]:
    """
    Get the expiration datetime of a token without full verification.
    
    Args:
        token: Encoded JWT token
        
    Returns:
        Expiration datetime if parseable, None otherwise
    """
    try:
        # Decode without verification to check expiration
        unverified = jwt.get_unverified_claims(token)
        exp = unverified.get("exp")
        if exp:
            return datetime.fromtimestamp(exp, tz=timezone.utc)
        return None
    except JWTError:
        return None
