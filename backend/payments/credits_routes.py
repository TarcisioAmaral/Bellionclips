"""
Credits API Routes

Provides endpoints for credit balance and usage history.
"""

from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from auth.dependencies import get_current_user, CurrentUser
from repositories.payment_repository import PaymentRepository


router = APIRouter(prefix="/api/credits", tags=["credits"])


# Response models
class CreditBalanceResponse(BaseModel):
    """Current credit balance response."""
    credits_balance: int
    plan_type: str
    is_low: bool  # Less than 15 credits
    is_empty: bool  # Zero credits


class CreditTransactionResponse(BaseModel):
    """Single credit transaction."""
    id: str
    amount: int
    action: str
    balance_after: int
    description: Optional[str]
    job_id: Optional[str]
    created_at: datetime


class CreditHistoryResponse(BaseModel):
    """Paginated credit history response."""
    transactions: List[CreditTransactionResponse]
    total_count: int
    limit: int
    offset: int
    has_more: bool


@router.get("/balance", response_model=CreditBalanceResponse)
async def get_credit_balance(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current credit balance for authenticated user.
    """
    from repositories.user_repository import UserRepository
    
    user_repo = UserRepository(db)
    db_user = await user_repo.get_user_by_id(user.id)
    
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    balance = db_user.credits_balance
    
    return CreditBalanceResponse(
        credits_balance=balance,
        plan_type=db_user.plan_type,
        is_low=balance < 15,
        is_empty=balance <= 0
    )


@router.get("/history", response_model=CreditHistoryResponse)
async def get_credit_history(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    action: Optional[str] = Query(default=None, description="Filter by action type: usage, purchase, bonus"),
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated credit transaction history for authenticated user.
    
    - **limit**: Maximum number of transactions (1-100)
    - **offset**: Number of transactions to skip for pagination
    - **action**: Optional filter by transaction type
    """
    payment_repo = PaymentRepository(db)
    
    # Get transactions - note: filtering by action would require extending the repository
    transactions = await payment_repo.get_user_transactions(
        user_id=user.id,
        limit=limit + 1,  # Fetch one extra to check if there are more
        offset=offset
    )
    
    # Filter by action if specified
    if action:
        transactions = [t for t in transactions if t.action == action]
    
    # Check if there are more results
    has_more = len(transactions) > limit
    if has_more:
        transactions = transactions[:limit]
    
    # Transform to response model
    transaction_responses = [
        CreditTransactionResponse(
            id=str(t.id),
            amount=t.amount,
            action=t.action,
            balance_after=t.balance_after,
            description=t.description,
            job_id=str(t.job_id) if t.job_id else None,
            created_at=t.created_at
        )
        for t in transactions
    ]
    
    return CreditHistoryResponse(
        transactions=transaction_responses,
        total_count=len(transaction_responses),  # Simplified - would need count query for accurate total
        limit=limit,
        offset=offset,
        has_more=has_more
    )


@router.get("/check/{required_credits}")
async def check_sufficient_credits(
    required_credits: int,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Check if user has sufficient credits for an operation.
    
    Returns 200 if sufficient, 402 Payment Required if not.
    """
    payment_repo = PaymentRepository(db)
    
    has_sufficient, current_balance = await payment_repo.ensure_sufficient_credits(
        user_id=user.id,
        required_credits=required_credits
    )
    
    if not has_sufficient:
        raise HTTPException(
            status_code=402,
            detail={
                "message": "Insufficient credits",
                "required_credits": required_credits,
                "current_balance": current_balance,
                "upgrade_url": "/pricing"
            }
        )
    
    return {
        "sufficient": True,
        "current_balance": current_balance,
        "required_credits": required_credits,
        "remaining_after": current_balance - required_credits
    }
