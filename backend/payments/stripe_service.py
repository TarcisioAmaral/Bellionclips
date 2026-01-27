"""
Stripe Payment Service for BellionClips

Provides Stripe Checkout session creation and webhook handling
for subscription payments and credit purchases.

Endpoints:
- POST /api/checkout/session - Create a Stripe Checkout session
- POST /api/webhooks/stripe - Handle Stripe webhook events
- GET /api/payments/history - Get user's payment history
"""

import os
import logging
from typing import Optional
from datetime import datetime

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from auth.dependencies import get_current_user, CurrentUser
from repositories.payment_repository import PaymentRepository

logger = logging.getLogger(__name__)

# Initialize Stripe with secret key
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")

# Create router
router = APIRouter(prefix="/api", tags=["payments"])

# Plan configuration
PLAN_CONFIG = {
    "STARTER": {
        "price_id_env": "STRIPE_PRICE_STARTER",
        "credits": 150,
        "name": "Starter Plan",
        "amount": 1500,  # $15.00 in cents
    },
    "PRO": {
        "price_id_env": "STRIPE_PRICE_PRO",
        "credits": 300,
        "name": "Pro Plan",
        "amount": 2900,  # $29.00 in cents
    }
}


# Request/Response Models
class CheckoutSessionRequest(BaseModel):
    """Request body for creating a checkout session."""
    plan: str  # STARTER or PRO
    success_url: Optional[str] = None
    cancel_url: Optional[str] = None


class CheckoutSessionResponse(BaseModel):
    """Response containing the Stripe Checkout URL."""
    checkout_url: str
    session_id: str


class TransactionResponse(BaseModel):
    """Response for a single transaction."""
    id: str
    action: str
    amount: int
    balance_after: int
    description: Optional[str]
    created_at: datetime


class PaymentHistoryResponse(BaseModel):
    """Response for payment history."""
    transactions: list[TransactionResponse]
    total: int


@router.post("/checkout/session", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    request: CheckoutSessionRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a Stripe Checkout session for upgrading to a paid plan.
    
    Requires authentication. The user_id is passed in session metadata
    for secure webhook processing.
    """
    # Validate plan
    plan_upper = request.plan.upper()
    if plan_upper not in PLAN_CONFIG:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid plan. Must be one of: {list(PLAN_CONFIG.keys())}"
        )
    
    plan = PLAN_CONFIG[plan_upper]
    price_id = os.getenv(plan["price_id_env"])
    
    if not price_id or price_id.startswith("price_"):
        # Fallback: create a session with custom amount if no price ID configured
        # This is for development/testing without Stripe Dashboard setup
        logger.warning(f"No valid price ID for {plan_upper}, using checkout with custom amount")
    
    # Get frontend URL for redirects
    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3001")
    success_url = request.success_url or f"{frontend_url}?payment=success"
    cancel_url = request.cancel_url or f"{frontend_url}?payment=cancelled"
    
    try:
        # Create Stripe Checkout Session
        checkout_params = {
            "mode": "payment",
            "success_url": success_url,
            "cancel_url": cancel_url,
            "client_reference_id": user.id,  # For tracking
            "metadata": {
                "user_id": user.id,
                "plan_type": plan_upper,
                "credits": str(plan["credits"]),
            },
            "customer_email": user.email,
        }
        
        # Use price ID if available, otherwise use line_items with amount
        if price_id and not price_id.startswith("price_your"):
            checkout_params["line_items"] = [{
                "price": price_id,
                "quantity": 1,
            }]
        else:
            # Development mode: use custom amount
            checkout_params["line_items"] = [{
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": plan["name"],
                        "description": f"{plan['credits']} minutes of video processing",
                    },
                    "unit_amount": plan["amount"],
                },
                "quantity": 1,
            }]
        
        session = stripe.checkout.Session.create(**checkout_params)
        
        logger.info(f"Created checkout session {session.id} for user {user.id}, plan {plan_upper}")
        
        return CheckoutSessionResponse(
            checkout_url=session.url,
            session_id=session.id
        )
        
    except stripe.error.StripeError as e:
        logger.error(f"Stripe error creating checkout session: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to create payment session. Please try again."
        )


@router.post("/webhooks/stripe", include_in_schema=False)
async def stripe_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Handle Stripe webhook events.
    
    Verifies webhook signature and processes checkout.session.completed events
    to update user plans and add credits.
    
    No authentication required (signature verification instead).
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    
    if not sig_header:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing Stripe signature"
        )
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except ValueError as e:
        logger.error(f"Invalid webhook payload: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payload"
        )
    except stripe.error.SignatureVerificationError as e:
        logger.error(f"Invalid webhook signature: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid signature"
        )
    
    # Handle the event
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        await handle_checkout_completed(session, db)
    else:
        logger.info(f"Unhandled webhook event type: {event['type']}")
    
    return {"status": "ok"}


async def handle_checkout_completed(session: dict, db: AsyncSession):
    """
    Process a completed checkout session.
    
    Updates user's plan, adds credits, and records the transaction.
    """
    metadata = session.get("metadata", {})
    user_id = metadata.get("user_id")
    plan_type = metadata.get("plan_type")
    credits_str = metadata.get("credits", "0")
    
    if not user_id or not plan_type:
        logger.error(f"Missing metadata in checkout session: {session.get('id')}")
        return
    
    try:
        credits = int(credits_str)
    except ValueError:
        credits = PLAN_CONFIG.get(plan_type, {}).get("credits", 0)
    
    payment_repo = PaymentRepository(db)
    
    # Check for duplicate processing (idempotency)
    existing = await payment_repo.get_transaction_by_stripe_id(session.get("id"))
    if existing:
        logger.info(f"Webhook already processed for session {session.get('id')}")
        return
    
    # Update user's plan
    stripe_customer_id = session.get("customer")
    user = await payment_repo.update_user_plan(
        user_id=user_id,
        plan_type=plan_type,
        stripe_customer_id=stripe_customer_id,
        credits_to_add=credits
    )
    
    if not user:
        logger.error(f"User not found for checkout session: {user_id}")
        return
    
    # Record the transaction
    amount_paid = session.get("amount_total", 0)
    transaction = await payment_repo.create_credit_transaction(
        user_id=user_id,
        amount=credits,
        action="purchase",
        description=f"Upgraded to {plan_type} plan (+{credits} credits)",
        stripe_payment_id=session.get("id")
    )
    
    if transaction:
        logger.info(
            f"Processed payment for user {user_id}: "
            f"plan={plan_type}, credits={credits}, session={session.get('id')}"
        )
    else:
        logger.error(f"Failed to create transaction for session {session.get('id')}")


@router.get("/payments/history", response_model=PaymentHistoryResponse)
async def get_payment_history(
    limit: int = 50,
    offset: int = 0,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get the authenticated user's payment/credit transaction history.
    """
    payment_repo = PaymentRepository(db)
    transactions = await payment_repo.get_user_transactions(
        user_id=user.id,
        limit=min(limit, 100),  # Cap at 100
        offset=offset
    )
    
    return PaymentHistoryResponse(
        transactions=[
            TransactionResponse(
                id=str(t.id),
                action=t.action,
                amount=t.amount,
                balance_after=t.balance_after,
                description=t.description,
                created_at=t.created_at
            )
            for t in transactions
        ],
        total=len(transactions)
    )
