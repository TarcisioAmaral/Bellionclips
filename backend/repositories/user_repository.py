"""
User Repository for Database Operations

Provides async database operations for User entities.
Follows the same patterns as JobRepository for consistency.
"""

import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.db_models import User as UserDB


class UserRepository:
    """
    Repository for User database operations.
    Provides async CRUD operations for authentication.
    """
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_user_by_id(self, user_id: str) -> Optional[UserDB]:
        """
        Get a user by their UUID.
        
        Args:
            user_id: User's UUID as string
            
        Returns:
            User database model or None if not found
        """
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return None
            
        result = await self.session.execute(
            select(UserDB).where(UserDB.id == user_uuid)
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_email(self, email: str) -> Optional[UserDB]:
        """
        Get a user by email address.
        
        Args:
            email: User's email address
            
        Returns:
            User database model or None if not found
        """
        result = await self.session.execute(
            select(UserDB).where(UserDB.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_google_id(self, google_id: str) -> Optional[UserDB]:
        """
        Get a user by their Google OAuth ID.
        
        Args:
            google_id: User's Google ID
            
        Returns:
            User database model or None if not found
        """
        result = await self.session.execute(
            select(UserDB).where(UserDB.google_id == google_id)
        )
        return result.scalar_one_or_none()
    
    async def create_user(
        self,
        email: str,
        name: str,
        google_id: Optional[str] = None,
        picture_url: Optional[str] = None,
        plan_type: str = "FREE",
        credits_balance: int = 60
    ) -> UserDB:
        """
        Create a new user.
        
        Args:
            email: User's email address
            name: User's display name
            google_id: Optional Google OAuth ID
            picture_url: Optional profile picture URL
            plan_type: Subscription plan type (default: FREE)
            credits_balance: Initial credits (default: 60)
            
        Returns:
            Created User database model
        """
        user = UserDB(
            id=uuid.uuid4(),
            email=email,
            name=name,
            google_id=google_id,
            picture_url=picture_url,
            plan_type=plan_type,
            credits_balance=credits_balance,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        
        return user
    
    async def get_or_create_user_by_google_id(
        self,
        google_id: str,
        email: str,
        name: str,
        picture_url: Optional[str] = None
    ) -> tuple[UserDB, bool]:
        """
        Get existing user by Google ID or create a new one.
        
        This is the primary method for OAuth authentication.
        If user exists, returns the existing user.
        If not, creates a new user with the provided details.
        
        Args:
            google_id: User's Google OAuth ID (unique identifier)
            email: User's email address
            name: User's display name from Google profile
            picture_url: Optional profile picture URL
            
        Returns:
            Tuple of (User, created) where created is True if new user was created
        """
        # First try to find by google_id
        existing_user = await self.get_user_by_google_id(google_id)
        if existing_user:
            # Update profile info if changed
            if existing_user.email != email or existing_user.name != name:
                existing_user.email = email
                existing_user.name = name
                if picture_url:
                    existing_user.picture_url = picture_url
                existing_user.updated_at = datetime.utcnow()
                await self.session.commit()
                await self.session.refresh(existing_user)
            return existing_user, False
        
        # Check if email already exists (user might have signed up differently)
        email_user = await self.get_user_by_email(email)
        if email_user:
            # Link Google ID to existing account
            email_user.google_id = google_id
            if picture_url and not email_user.picture_url:
                email_user.picture_url = picture_url
            email_user.updated_at = datetime.utcnow()
            await self.session.commit()
            await self.session.refresh(email_user)
            return email_user, False
        
        # Create new user
        new_user = await self.create_user(
            email=email,
            name=name,
            google_id=google_id,
            picture_url=picture_url
        )
        
        return new_user, True
    
    async def update_user_profile(
        self,
        user_id: str,
        name: Optional[str] = None,
        picture_url: Optional[str] = None
    ) -> Optional[UserDB]:
        """
        Update user profile information.
        
        Args:
            user_id: User's UUID as string
            name: Optional new display name
            picture_url: Optional new profile picture URL
            
        Returns:
            Updated User or None if not found
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        if name:
            user.name = name
        if picture_url:
            user.picture_url = picture_url
        user.updated_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(user)
        
        return user
