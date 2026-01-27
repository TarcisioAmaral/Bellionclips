"""
JobRepository CRUD Tests for BellionClips

Tests async database operations for Job and Clip entities.
"""

import pytest
import pytest_asyncio
import asyncio
import uuid
import os
from datetime import datetime

# Set test environment
os.environ.setdefault("ENVIRONMENT", "development")


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session():
    """Provide a database session for testing."""
    from database import AsyncSessionLocal
    
    async with AsyncSessionLocal() as session:
        yield session
        # Rollback any changes after test
        await session.rollback()


@pytest_asyncio.fixture
async def job_repository(db_session):
    """Provide a JobRepository instance for testing."""
    from repositories.job_repository import JobRepository
    return JobRepository(db_session)


class TestJobRepositoryCreate:
    """Test JobRepository.create_job method."""

    @pytest.mark.asyncio
    async def test_create_job_returns_pydantic_model(self, job_repository):
        """AC3: create_job should return a Pydantic Job model."""
        from models.schemas import Job
        
        job = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=test123",
            clip_duration_min=30,
            clip_duration_max=60,
            caption_style="karaoke",
            aspect_ratio="9:16"
        )
        
        assert isinstance(job, Job), "create_job must return a Pydantic Job model"
        assert job.id is not None, "Job must have an ID"
        assert job.youtube_url == "https://www.youtube.com/watch?v=test123"
        assert job.status.value == "QUEUED", "New job should have QUEUED status"

    @pytest.mark.asyncio
    async def test_create_job_with_user_id(self, job_repository):
        """AC3: create_job should accept optional user_id."""
        user_id = uuid.uuid4()
        
        job = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=test456",
            user_id=user_id
        )
        
        # Note: user_id won't be in the returned Pydantic model
        # but should be stored in DB
        assert job.id is not None


class TestJobRepositoryRead:
    """Test JobRepository.get_job method."""

    @pytest.mark.asyncio
    async def test_get_job_returns_created_job(self, job_repository):
        """AC3: get_job should return the job that was created."""
        created = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=gettest"
        )
        
        retrieved = await job_repository.get_job(created.id)
        
        assert retrieved is not None, "get_job should find the created job"
        assert retrieved.id == created.id
        assert retrieved.youtube_url == created.youtube_url

    @pytest.mark.asyncio
    async def test_get_job_returns_none_for_invalid_id(self, job_repository):
        """AC3: get_job should return None for non-existent job."""
        fake_id = str(uuid.uuid4())
        
        result = await job_repository.get_job(fake_id)
        
        assert result is None, "get_job should return None for non-existent ID"

    @pytest.mark.asyncio
    async def test_get_job_returns_none_for_invalid_uuid(self, job_repository):
        """AC3: get_job should gracefully handle invalid UUIDs."""
        result = await job_repository.get_job("not-a-uuid")
        
        assert result is None, "get_job should return None for invalid UUID format"


class TestJobRepositoryUpdate:
    """Test JobRepository.update_job_status method."""

    @pytest.mark.asyncio
    async def test_update_job_status(self, job_repository):
        """AC3: update_job_status should update the job status."""
        from models.schemas import JobStatus
        
        job = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=updatetest"
        )
        
        updated = await job_repository.update_job_status(
            job.id, 
            JobStatus.DOWNLOADING,
            progress=10,
            current_stage="downloading"
        )
        
        assert updated is not None
        assert updated.status == JobStatus.DOWNLOADING
        assert updated.progress == 10
        assert updated.current_stage == "downloading"

    @pytest.mark.asyncio
    async def test_update_job_status_with_error(self, job_repository):
        """AC3: update_job_status should handle error state."""
        from models.schemas import JobStatus
        
        job = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=errortest"
        )
        
        updated = await job_repository.update_job_status(
            job.id,
            JobStatus.FAILED,
            error="Download failed: video unavailable"
        )
        
        assert updated is not None
        assert updated.status == JobStatus.FAILED
        assert updated.error == "Download failed: video unavailable"


class TestJobRepositoryClips:
    """Test JobRepository clip operations."""

    @pytest.mark.asyncio
    async def test_add_clip_to_job(self, job_repository):
        """AC3: add_clip should create a clip associated with a job."""
        from models.schemas import Clip
        
        job = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=cliptest"
        )
        
        clip = await job_repository.add_clip(
            job_id=job.id,
            filename="test_clip_001.mp4",
            title="Test Viral Moment",
            description="A test clip description",
            duration_seconds=45.5,
            viral_score=85,
            start_time=120.0,
            end_time=165.5
        )
        
        assert clip is not None
        assert isinstance(clip, Clip)
        assert clip.filename == "test_clip_001.mp4"
        assert clip.title == "Test Viral Moment"
        assert clip.viral_score == 85

    @pytest.mark.asyncio
    async def test_get_job_includes_clips(self, job_repository):
        """AC3: get_job should include associated clips."""
        job = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=cliplisttest"
        )
        
        await job_repository.add_clip(
            job_id=job.id,
            filename="clip1.mp4",
            title="Clip 1"
        )
        
        await job_repository.add_clip(
            job_id=job.id,
            filename="clip2.mp4",
            title="Clip 2"
        )
        
        retrieved = await job_repository.get_job(job.id)
        
        assert retrieved is not None
        assert len(retrieved.clips) == 2
        assert retrieved.clips[0].filename in ["clip1.mp4", "clip2.mp4"]


class TestDatabasePersistence:
    """Test data persistence (AC5)."""

    @pytest.mark.asyncio
    async def test_job_persists_in_database(self, job_repository):
        """AC5: Jobs should persist in the database."""
        from database import AsyncSessionLocal
        from repositories.job_repository import JobRepository
        
        # Create a job
        job = await job_repository.create_job(
            youtube_url="https://www.youtube.com/watch?v=persisttest"
        )
        job_id = job.id
        
        # Create a new session and repository to simulate "restart"
        async with AsyncSessionLocal() as new_session:
            new_repo = JobRepository(new_session)
            retrieved = await new_repo.get_job(job_id)
            
            assert retrieved is not None, "Job should persist across sessions"
            assert retrieved.youtube_url == "https://www.youtube.com/watch?v=persisttest"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
