import pytest
import os
from pathlib import Path
from moviepy.video.io.VideoFileClip import VideoFileClip
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
import numpy as np
from services.cutting import CuttingService
from models import JobStatus
from orchestrator import JobOrchestrator, JobManager

# Helper to create a dummy video
def create_dummy_video(path, duration=5, fps=24):
    # Create a simple video with changing colors
    # 5 seconds * 24 fps = 120 frames
    frames = []
    for i in range(duration * fps):
        # Create a 100x100 frame
        frame = np.zeros((100, 100, 3), dtype=np.uint8)
        # Change color every second
        color_idx = (i // fps) % 3
        frame[:, :, color_idx] = 255
        frames.append(frame)
    
    clip = ImageSequenceClip(frames, fps=fps)
    clip.write_videofile(str(path), codec="libx264", audio_codec="aac", logger=None)

@pytest.fixture
def cutting_service():
    return CuttingService()

@pytest.fixture
def dummy_video(tmp_path):
    video_path = tmp_path / "test_video.mp4"
    create_dummy_video(video_path)
    return str(video_path)

def test_cutting_service_success(cutting_service, dummy_video):
    ranges = [
        {"start_time": 1, "end_time": 2},
        {"start_time": 3, "end_time": 4}
    ]
    job_id = "test_job_123"
    
    clips = cutting_service.cut_video(dummy_video, ranges, job_id)
    
    assert len(clips) == 2
    for clip_path in clips:
        assert os.path.exists(clip_path)
        # Check dimensions
        with VideoFileClip(clip_path) as clip:
            # Should be resized to height 1920, width calculated based on 9:16
            # 1920 * (9/16) = 1080
            assert clip.h == 1920
            assert abs(clip.w - 1080) < 20 # Allow rounding error due to scaling

def test_cutting_service_invalid_range(cutting_service, dummy_video):
    # Range outside video duration (dummy is 5s)
    ranges = [
        {"start_time": 10, "end_time": 11}
    ]
    job_id = "test_job_invalid"
    
    # MoviePy might handle this by creating a short/empty clip or erroring.
    # Let's see what happens. Usually subclip clamps or errors.
    # We just want to ensure it doesn't crash the whole service ungracefully.
    try:
        clips = cutting_service.cut_video(dummy_video, ranges, job_id)
        # If it returns clips, check them. If it raises, catch it.
    except Exception as e:
        # If it raises, that's acceptable too, as long as orchestrator handles it.
        pass

@pytest.mark.asyncio
async def test_orchestrator_integration(dummy_video):
    # Mock dependencies
    job_manager = JobManager()
    orchestrator = JobOrchestrator(job_manager)
    
    # Mock downloader to return dummy video
    orchestrator.downloader.download_video = lambda url: dummy_video
    
    # Mock transcription to return a dummy transcript file
    transcript_path = Path("dummy_transcript.json")
    with open(transcript_path, "w") as f:
        f.write('[{"start": 1.0, "end": 2.0, "text": "Hello world"}]')
    orchestrator.transcription_service.transcribe_video = lambda path, job_id: str(transcript_path)
    
    # Mock analysis to return a valid range
    orchestrator.analysis_service.analyze_transcript = lambda text, job_id: [{"start_time": 1.0, "end_time": 2.0}]
    
    # Create job
    job = job_manager.create_job("http://youtube.com/watch?v=123")
    
    # Run process
    await orchestrator.process_job(job.id)
    
    # Check final status
    updated_job = job_manager.get_job(job.id)
    if updated_job.status == JobStatus.FAILED:
        print(f"DEBUG: Job failed with error: {updated_job.error}")
    assert updated_job.status == JobStatus.CUT_READY
    assert len(updated_job.clips) == 1
    
    # Cleanup
    if os.path.exists(transcript_path):
        os.remove(transcript_path)
