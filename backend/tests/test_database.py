"""
Database Connection Tests for BellionClips

Tests database connectivity and basic operations.
"""

import pytest
import asyncio
import os
from unittest.mock import patch

# Set test environment
os.environ.setdefault("ENVIRONMENT", "development")


class TestDatabaseConnection:
    """Test database connection and configuration."""

    def test_database_url_configured(self):
        """AC1: Verify DATABASE_URL is configured."""
        from dotenv import load_dotenv
        load_dotenv()
        
        database_url = os.getenv("DATABASE_URL")
        assert database_url is not None, "DATABASE_URL must be set in .env"
        assert "postgresql" in database_url, "DATABASE_URL must be a PostgreSQL connection string"
        assert "bellionclips" in database_url, "DATABASE_URL should connect to bellionclips database"

    def test_database_url_sync_configured(self):
        """AC7: Verify DATABASE_URL_SYNC is configured for Alembic."""
        from dotenv import load_dotenv
        load_dotenv()
        
        database_url_sync = os.getenv("DATABASE_URL_SYNC")
        assert database_url_sync is not None, "DATABASE_URL_SYNC must be set for Alembic"
        assert "postgresql://" in database_url_sync, "DATABASE_URL_SYNC must use sync driver"

    def test_ssl_mode_configurable(self):
        """AC6: Verify SSL mode is configurable via environment."""
        from dotenv import load_dotenv
        load_dotenv()
        
        ssl_mode = os.getenv("DATABASE_SSL_MODE", "disable")
        assert ssl_mode in ["disable", "require", "verify-ca", "verify-full"], \
            f"DATABASE_SSL_MODE must be a valid PostgreSQL SSL mode, got {ssl_mode}"
    
    def test_database_module_imports(self):
        """Verify database module can be imported without errors."""
        try:
            from database import Base, engine, AsyncSessionLocal, get_db
            assert Base is not None
            assert engine is not None
            assert AsyncSessionLocal is not None
            assert get_db is not None
        except ImportError as e:
            pytest.fail(f"Failed to import database module: {e}")

    def test_db_models_import(self):
        """AC2: Verify SQLAlchemy models can be imported."""
        try:
            from models.db_models import User, Job, Clip, CreditTransaction
            assert User is not None
            assert Job is not None
            assert Clip is not None
            assert CreditTransaction is not None
        except ImportError as e:
            pytest.fail(f"Failed to import db_models: {e}")


class TestDatabaseModels:
    """Test SQLAlchemy model definitions."""

    def test_user_model_fields(self):
        """AC2: Verify User model has required fields."""
        from models.db_models import User
        
        # Check that expected columns exist
        mapper = User.__mapper__
        column_names = [c.key for c in mapper.columns]
        
        required_fields = ['id', 'email', 'name', 'google_id', 'plan_type', 'credits_balance', 'created_at']
        for field in required_fields:
            assert field in column_names, f"User model missing required field: {field}"

    def test_job_model_fields(self):
        """AC2: Verify Job model has required fields."""
        from models.db_models import Job
        
        mapper = Job.__mapper__
        column_names = [c.key for c in mapper.columns]
        
        required_fields = ['id', 'user_id', 'youtube_url', 'status', 'progress', 'created_at']
        for field in required_fields:
            assert field in column_names, f"Job model missing required field: {field}"

    def test_job_user_relationship(self):
        """AC2: Verify Job has nullable user_id FK for backward compatibility."""
        from models.db_models import Job
        
        user_id_column = Job.__table__.c.user_id
        assert user_id_column.nullable is True, "user_id should be nullable for backward compatibility"

    def test_clip_model_fields(self):
        """AC2: Verify Clip model has required fields."""
        from models.db_models import Clip
        
        mapper = Clip.__mapper__
        column_names = [c.key for c in mapper.columns]
        
        required_fields = ['id', 'job_id', 'filename', 'title', 'duration_seconds']
        for field in required_fields:
            assert field in column_names, f"Clip model missing required field: {field}"

    def test_credit_transaction_model_fields(self):
        """AC2: Verify CreditTransaction model has required fields."""
        from models.db_models import CreditTransaction
        
        mapper = CreditTransaction.__mapper__
        column_names = [c.key for c in mapper.columns]
        
        required_fields = ['id', 'user_id', 'action', 'amount', 'balance_after', 'created_at']
        for field in required_fields:
            assert field in column_names, f"CreditTransaction model missing required field: {field}"


class TestJobRepository:
    """Test JobRepository database operations."""

    def test_job_repository_imports(self):
        """Verify JobRepository can be imported."""
        try:
            from repositories.job_repository import JobRepository
            assert JobRepository is not None
        except ImportError as e:
            pytest.fail(f"Failed to import JobRepository: {e}")

    def test_job_repository_methods_exist(self):
        """AC3: Verify JobRepository has CRUD methods."""
        from repositories.job_repository import JobRepository
        
        # Check that expected methods exist
        assert hasattr(JobRepository, 'create_job'), "JobRepository must have create_job method"
        assert hasattr(JobRepository, 'get_job'), "JobRepository must have get_job method"
        assert hasattr(JobRepository, 'update_job_status'), "JobRepository must have update_job_status method"
        assert hasattr(JobRepository, 'add_clip'), "JobRepository must have add_clip method"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
