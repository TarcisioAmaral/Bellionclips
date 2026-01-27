import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app, job_orchestrator
from models.schemas import JobStatus

client = TestClient(app)

def test_create_job_valid_url():
    """Test creating a job with a valid YouTube URL"""
    # Mock the background task execution to avoid actual download
    with patch.object(job_orchestrator, 'process_job') as mock_process:
        response = client.post("/api/jobs", json={"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"})
        assert response.status_code == 200
        data = response.json()
        assert data["youtube_url"] == "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert data["status"] == JobStatus.QUEUED
        assert "id" in data
        
        # Verify background task was added (FastAPI TestClient triggers them, but we mocked the method)
        # Actually TestClient runs background tasks synchronously.
        # Since we mocked process_job, it should be called.
        mock_process.assert_called_once()

def test_create_job_invalid_url():
    """Test creating a job with an invalid URL"""
    response = client.post("/api/jobs", json={"url": "https://notyoutube.com/video"})
    assert response.status_code == 422  # Validation error

@pytest.mark.asyncio
async def test_job_orchestrator_flow():
    """Test the orchestration flow (mocking downloader)"""
    # Mock downloader
    with patch('orchestrator.YouTubeDownloader') as MockDownloader:
        mock_instance = MockDownloader.return_value
        mock_instance.download_video.return_value = "/path/to/video.mp4"
        
        # Re-init orchestrator with mock
        from orchestrator import JobManager, JobOrchestrator
        manager = JobManager()
        orchestrator = JobOrchestrator(manager)
        orchestrator.downloader = mock_instance # Inject mock
        
        # Create job
        job = manager.create_job("https://www.youtube.com/watch?v=test")
        
        # Run process
        await orchestrator.process_job(job.id)
        
        # Verify status transitions
        # Since it runs sequentially in test, we can only check final state
        updated_job = manager.get_job(job.id)
        assert updated_job.status == JobStatus.DOWNLOADED
        
        # Verify download called
        mock_instance.download_video.assert_called_with("https://www.youtube.com/watch?v=test")

@pytest.mark.asyncio
async def test_job_orchestrator_failure():
    """Test the orchestration flow when download fails"""
    # Mock downloader to raise exception
    with patch('orchestrator.YouTubeDownloader') as MockDownloader:
        mock_instance = MockDownloader.return_value
        mock_instance.download_video.side_effect = Exception("Download failed")
        
        # Re-init orchestrator
        from orchestrator import JobManager, JobOrchestrator
        manager = JobManager()
        orchestrator = JobOrchestrator(manager)
        orchestrator.downloader = mock_instance
        
        # Create job
        job = manager.create_job("https://www.youtube.com/watch?v=fail")
        
        # Run process
        await orchestrator.process_job(job.id)
        
        # Verify status is FAILED
        updated_job = manager.get_job(job.id)
        assert updated_job.status == JobStatus.FAILED
        assert "Download failed" in updated_job.error
