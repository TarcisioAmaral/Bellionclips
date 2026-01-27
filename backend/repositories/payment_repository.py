"""
Payment Repository for Database Operations

Provides async database operations for payment-related entities:
- Credit transactions tracking
- User plan updates
- Payment history queries

Follows the same patterns as UserRepository and JobRepository for consistency.
"""

import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from models.db_models import User as UserDB, CreditTransaction as CreditTransactionDB


class PaymentRepository:
    """
    Repository for payment-related database operations.
    Provides async CRUD operations for credit transactions and plan management.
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
    
    async def update_user_plan(
        self,
        user_id: str,
        plan_type: str,
        stripe_customer_id: Optional[str] = None,
        credits_to_add: int = 0
    ) -> Optional[UserDB]:
        """
        Update user's subscription plan and optionally add credits.
        
        Args:
            user_id: User's UUID as string
            plan_type: New plan type (FREE, STARTER, PRO)
            stripe_customer_id: Optional Stripe customer ID to store
            credits_to_add: Credits to add to the user's balance
            
        Returns:
            Updated User or None if not found
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        user.plan_type = plan_type
        if stripe_customer_id:
            user.stripe_customer_id = stripe_customer_id
        if credits_to_add > 0:
            user.credits_balance += credits_to_add
        user.updated_at = datetime.utcnow()
        
        await self.session.commit()
        await self.session.refresh(user)
        
        return user
    
    async def create_credit_transaction(
        self,
        user_id: str,
        amount: int,
        action: str,
        description: Optional[str] = None,
        stripe_payment_id: Optional[str] = None,
        job_id: Optional[str] = None
    ) -> Optional[CreditTransactionDB]:
        """
        Create a new credit transaction record.
        
        Args:
            user_id: User's UUID as string
            amount: Credit amount (positive for credit, negative for debit)
            action: Transaction type (e.g., "purchase", "usage", "bonus")
            description: Optional description of the transaction
            stripe_payment_id: Optional Stripe payment/session ID
            job_id: Optional job ID if this is a usage transaction
            
        Returns:
            Created CreditTransaction or None if user not found
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        try:
            user_uuid = uuid.UUID(user_id)
            job_uuid = uuid.UUID(job_id) if job_id else None
        except ValueError:
            return None
        
        # Calculate balance after this transaction
        balance_after = user.credits_balance + amount
        
        transaction = CreditTransactionDB(
            id=uuid.uuid4(),
            user_id=user_uuid,
            action=action,
            amount=amount,
            balance_after=balance_after,
            description=description,
            stripe_payment_id=stripe_payment_id,
            job_id=job_uuid,
            created_at=datetime.utcnow()
        )
        
        # Update user's credit balance
        user.credits_balance = balance_after
        user.updated_at = datetime.utcnow()
        
        self.session.add(transaction)
        await self.session.commit()
        await self.session.refresh(transaction)
        
        return transaction
    
    async def get_user_transactions(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> List[CreditTransactionDB]:
        """
        Get transaction history for a user.
        
        Args:
            user_id: User's UUID as string
            limit: Maximum number of transactions to return
            offset: Number of transactions to skip
            
        Returns:
            List of CreditTransaction records, ordered by most recent first
        """
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return []
        
        result = await self.session.execute(
            select(CreditTransactionDB)
            .where(CreditTransactionDB.user_id == user_uuid)
            .order_by(desc(CreditTransactionDB.created_at))
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())
    
    async def get_transaction_by_stripe_id(
        self,
        stripe_payment_id: str
    ) -> Optional[CreditTransactionDB]:
        """
        Get a transaction by Stripe payment/session ID.
        Useful for idempotency checking in webhooks.
        
        Args:
            stripe_payment_id: Stripe payment or session ID
            
        Returns:
            CreditTransaction or None if not found
        """
        result = await self.session.execute(
            select(CreditTransactionDB)
            .where(CreditTransactionDB.stripe_payment_id == stripe_payment_id)
        )
        return result.scalar_one_or_none()
    
    async def deduct_credits(
        self,
        user_id: str,
        amount: int,
        job_id: Optional[str] = None,
        description: Optional[str] = None
    ) -> Optional[CreditTransactionDB]:
        """
        Deduct credits from a user's balance (usage transaction).
        
        Args:
            user_id: User's UUID as string
            amount: Positive integer representing credits to deduct
            job_id: Optional job ID associated with this deduction
            description: Optional description (e.g., video title/duration)
            
        Returns:
            Created CreditTransaction or None if user not found
            
        Note:
            Amount should be positive - it will be stored as negative in the transaction.
            1 credit = 1 minute of video processing.
        """
        if amount <= 0:
            return None
            
        # Create transaction with negative amount for deduction
        return await self.create_credit_transaction(
            user_id=user_id,
            amount=-amount,  # Negative for usage/deduction
            action="usage",
            description=description or f"Video processing: {amount} minutes",
            job_id=job_id
        )
    
    async def get_credit_balance(self, user_id: str) -> int:
        """
        Get the current credit balance for a user.
        
        Args:
            user_id: User's UUID as string
            
        Returns:
            Current credit balance (0 if user not found)
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return 0
        return user.credits_balance
    
    async def ensure_sufficient_credits(
        self,
        user_id: str,
        required_credits: int
    ) -> tuple[bool, int]:
        """
        Check if user has sufficient credits for an operation.
        
        Args:
            user_id: User's UUID as string
            required_credits: Number of credits needed
            
        Returns:
            Tuple of (has_sufficient_credits, current_balance)
        """
        balance = await self.get_credit_balance(user_id)
        return (balance >= required_credits, balance)

