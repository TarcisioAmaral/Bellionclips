"""
SQLAlchemy Database Models for BellionClips

Defines the database schema for users, jobs, clips, and credit transactions.
Compatible with existing Pydantic models in schemas.py.
"""

import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    String, Integer, Float, Text, DateTime, ForeignKey, 
    Enum as SQLEnum, JSON, Index, Boolean
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from database import Base


class User(Base):
    """
    User model for authentication and subscription management.
    """
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    google_id: Mapped[Optional[str]] = mapped_column(String(100), unique=True, nullable=True, index=True)
    picture_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    plan_type: Mapped[str] = mapped_column(String(20), default="FREE")
    stripe_customer_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    credits_balance: Mapped[int] = mapped_column(Integer, default=60)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow
    )

    # Relationships
    jobs: Mapped[List["Job"]] = relationship("Job", back_populates="user", cascade="all, delete-orphan")
    credit_transactions: Mapped[List["CreditTransaction"]] = relationship(
        "CreditTransaction", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User {self.email}>"


class Job(Base):
    """
    Job model for video processing tasks.
    Compatible with existing Job Pydantic model.
    """
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    # Nullable user_id for backward compatibility with existing jobs
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=True,
        index=True
    )
    youtube_url: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    progress: Mapped[int] = mapped_column(Integer, default=0)
    current_stage: Mapped[str] = mapped_column(String(50), default="queued")
    
    # Configuration fields
    clip_duration_min: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    clip_duration_max: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    caption_style: Mapped[str] = mapped_column(String(20), default="karaoke")
    aspect_ratio: Mapped[str] = mapped_column(String(10), default="9:16")
    
    # JSONB fields for complex data
    analysis_data: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User", back_populates="jobs")
    clips: Mapped[List["Clip"]] = relationship("Clip", back_populates="job", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Job {self.id} status={self.status}>"


class Clip(Base):
    """
    Clip model for generated video clips.
    Compatible with existing Clip Pydantic model.
    """
    __tablename__ = "clips"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("jobs.id", ondelete="CASCADE"), 
        nullable=False,
        index=True
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Metadata
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    hashtags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Video properties
    duration_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    viral_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    start_time: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    end_time: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # JSONB fields for complex data
    transcript: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    clip_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    job: Mapped["Job"] = relationship("Job", back_populates="clips")

    def __repr__(self) -> str:
        return f"<Clip {self.filename}>"


class CreditTransaction(Base):
    """
    Credit transaction model for tracking usage and payments.
    """
    __tablename__ = "credit_transactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False,
        index=True
    )
    action: Mapped[str] = mapped_column(String(30), nullable=False)  # e.g., "usage", "purchase", "bonus"
    amount: Mapped[int] = mapped_column(Integer, nullable=False)  # Positive for credit, negative for debit
    balance_after: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Optional references
    job_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("jobs.id", ondelete="SET NULL"), 
        nullable=True
    )
    stripe_payment_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="credit_transactions")

    def __repr__(self) -> str:
        return f"<CreditTransaction {self.action} {self.amount}>"


# Additional indexes for performance
Index("idx_jobs_user_status", Job.user_id, Job.status)
Index("idx_credit_transactions_user_created", CreditTransaction.user_id, CreditTransaction.created_at)
