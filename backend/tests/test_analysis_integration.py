import pytest
import os
import json
from unittest.mock import MagicMock, patch, mock_open
from services.analysis import AnalysisService
from orchestrator import JobOrchestrator, JobManager
from models.schemas import JobStatus

@pytest.fixture
def analysis_service():
    with patch('services.analysis.ViralCutsCrew', MagicMock()) as MockCrew:
        service = AnalysisService()
        service.crew = MockCrew.return_value
        yield service

@pytest.fixture
def job_manager():
    return JobManager()

@pytest.fixture
def orchestrator(job_manager):
    orch = JobOrchestrator(job_manager)
    orch.downloader = MagicMock()
    orch.transcription_service = MagicMock()
    orch.analysis_service = MagicMock()
    return orch

def test_analysis_service_initialization():
    with patch('services.analysis.ViralCutsCrew', MagicMock()):
        service = AnalysisService()
        assert service.crew is not None

def test_analyze_transcript_success(analysis_service):
    # Setup mock return
    mock_result = json.dumps({
        "viral_clips": [
            {"start_time": "00:10", "end_time": "00:20", "title": "Funny Clip", "reasoning": "LOL", "virality_score": 90}
        ]
    })
    analysis_service.crew.crew.return_value.kickoff.return_value = mock_result
    
    transcript_text = "Some transcript text"
    job_id = "test-job-1"
    
    result = analysis_service.analyze_transcript(transcript_text, job_id)
    
    assert len(result) == 1
    assert result[0]['title'] == "Funny Clip"
    analysis_service.crew.crew.return_value.kickoff.assert_called_once_with(inputs={'transcript': transcript_text})

def test_analyze_transcript_failure(analysis_service):
    analysis_service.crew.crew.return_value.kickoff.side_effect = RuntimeError("Agent failed")
    
    with pytest.raises(RuntimeError):
        analysis_service.analyze_transcript("text", "job-fail")

@pytest.mark.asyncio
async def test_orchestrator_flow_analysis_success(orchestrator, job_manager):
    job = job_manager.create_job("http://youtube.com/watch?v=123")
    job_id = job.id
    
    # Mock dependencies
    orchestrator.downloader.download_video.return_value = "path/to/video.mp4"
    orchestrator.transcription_service.transcribe_video.return_value = "path/to/transcript.json"
    
    # Mock reading transcript file
    mock_segments = [{"start": 0, "end": 10, "text": "Hello"}]
    
    # Mock analysis result
    mock_analysis_result = [{"title": "Clip 1"}]
    orchestrator.analysis_service.analyze_transcript.return_value = mock_analysis_result
    
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_segments))):
        await orchestrator.process_job(job_id)
    
    updated_job = job_manager.get_job(job_id)
    assert updated_job.status == JobStatus.ANALYZED
    assert updated_job.analysis_data == mock_analysis_result
    
    orchestrator.analysis_service.analyze_transcript.assert_called_once()

@pytest.mark.asyncio
async def test_orchestrator_flow_analysis_failure(orchestrator, job_manager):
    job = job_manager.create_job("http://youtube.com/watch?v=123")
    job_id = job.id
    
    orchestrator.downloader.download_video.return_value = "path/to/video.mp4"
    orchestrator.transcription_service.transcribe_video.return_value = "path/to/transcript.json"
    
    mock_segments = [{"start": 0, "end": 10, "text": "Hello"}]
    
    orchestrator.analysis_service.analyze_transcript.side_effect = RuntimeError("Analysis failed")
    
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_segments))):
        await orchestrator.process_job(job_id)
    
    updated_job = job_manager.get_job(job_id)
    assert updated_job.status == JobStatus.FAILED
    assert "Analysis failed" in updated_job.error
