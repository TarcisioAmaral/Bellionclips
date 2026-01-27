import pytest
import os
import shutil
from unittest.mock import MagicMock, patch
from services.transcription import TranscriptionService
from orchestrator import JobOrchestrator, JobManager
from models.schemas import JobStatus

# Test data paths
TEST_OUTPUT_DIR = "backend/tests/temp_transcripts"
TEST_VIDEO_PATH = "backend/tests/test_video.mp4"

@pytest.fixture
def transcription_service():
    # Setup
    if os.path.exists(TEST_OUTPUT_DIR):
        shutil.rmtree(TEST_OUTPUT_DIR)
    
    # Patch the Transcriber variable in the module to be a Mock class
    with patch('services.transcription.Transcriber', MagicMock()) as MockTranscriber:
        service = TranscriptionService(output_dir=TEST_OUTPUT_DIR)
        # Ensure the instance uses the mock
        service.transcriber = MockTranscriber.return_value
        
        yield service
    
    # Teardown
    if os.path.exists(TEST_OUTPUT_DIR):
        shutil.rmtree(TEST_OUTPUT_DIR)

@pytest.fixture
def job_manager():
    return JobManager()

@pytest.fixture
def orchestrator(job_manager):
    orch = JobOrchestrator(job_manager)
    # Mock dependencies
    orch.downloader = MagicMock()
    orch.transcription_service = MagicMock()
    return orch

def test_transcription_service_initialization():
    with patch('services.transcription.Transcriber', MagicMock()):
        service = TranscriptionService(output_dir=TEST_OUTPUT_DIR)
        assert os.path.exists(TEST_OUTPUT_DIR)
        assert service.transcriber is not None

def test_transcribe_video_success(transcription_service):
    # Setup mock return
    mock_segments = [
        {"start": 0.0, "end": 2.0, "text": "Hello world", "speaker": "SPEAKER_00"}
    ]
    transcription_service.transcriber.transcribe.return_value = mock_segments
    
    # Create dummy video file
    with open(TEST_VIDEO_PATH, "w") as f:
        f.write("dummy video content")
        
    try:
        job_id = "test-job-123"
        result_path = transcription_service.transcribe_video(TEST_VIDEO_PATH, job_id)
        
        assert result_path is not None
        assert os.path.exists(result_path)
        assert result_path.endswith(f"{job_id}.json")
        
        # Verify content
        import json
        with open(result_path, "r") as f:
            data = json.load(f)
            assert data == mock_segments
            
    finally:
        if os.path.exists(TEST_VIDEO_PATH):
            os.remove(TEST_VIDEO_PATH)

def test_transcribe_video_file_not_found(transcription_service):
    with pytest.raises(FileNotFoundError):
        transcription_service.transcribe_video("non_existent_video.mp4", "job-404")

def test_transcribe_video_failure(transcription_service):
    # Setup mock to raise exception
    transcription_service.transcriber.transcribe.side_effect = RuntimeError("WhisperX failed")
    
    # Create dummy video file
    with open(TEST_VIDEO_PATH, "w") as f:
        f.write("dummy video content")
        
    try:
        with pytest.raises(RuntimeError):
            transcription_service.transcribe_video(TEST_VIDEO_PATH, "job-fail")
    finally:
        if os.path.exists(TEST_VIDEO_PATH):
            os.remove(TEST_VIDEO_PATH)

@pytest.mark.asyncio
async def test_orchestrator_flow_success(orchestrator, job_manager):
    job = job_manager.create_job("http://youtube.com/watch?v=123")
    job_id = job.id
    
    # Mock downloader success
    orchestrator.downloader.download_video.return_value = "path/to/video.mp4"
    
    # Mock transcription success
    orchestrator.transcription_service.transcribe_video.return_value = "path/to/transcript.json"
    
    await orchestrator.process_job(job_id)
    
    updated_job = job_manager.get_job(job_id)
    assert updated_job.status == JobStatus.TRANSCRIBED
    
    # Verify calls
    orchestrator.downloader.download_video.assert_called_once()
    orchestrator.transcription_service.transcribe_video.assert_called_once_with("path/to/video.mp4", job_id)

@pytest.mark.asyncio
async def test_orchestrator_flow_transcription_failure(orchestrator, job_manager):
    job = job_manager.create_job("http://youtube.com/watch?v=123")
    job_id = job.id
    
    # Mock downloader success
    orchestrator.downloader.download_video.return_value = "path/to/video.mp4"
    
    # Mock transcription failure
    orchestrator.transcription_service.transcribe_video.side_effect = RuntimeError("Transcription error")
    
    await orchestrator.process_job(job_id)
    
    updated_job = job_manager.get_job(job_id)
    assert updated_job.status == JobStatus.FAILED
    assert "Transcription error" in updated_job.error
