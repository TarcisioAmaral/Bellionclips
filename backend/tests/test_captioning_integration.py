import os
import pytest
from pathlib import Path
from moviepy.editor import ColorClip
from services.captioning import CaptioningService

# Ensure output directory exists
OUTPUT_DIR = Path("videos_output/final")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

@pytest.fixture
def dummy_video(tmp_path):
    # Create a 5-second red video
    clip = ColorClip(size=(1080, 1920), color=(255, 0, 0), duration=5)
    video_path = tmp_path / "dummy_video.mp4"
    clip.write_videofile(str(video_path), fps=24)
    return str(video_path)

@pytest.fixture
def dummy_transcript():
    return [
        {
            "text": "Hello world",
            "start": 0.0,
            "end": 2.0,
            "words": [
                {"word": "Hello", "start": 0.0, "end": 1.0},
                {"word": "world", "start": 1.0, "end": 2.0}
            ]
        },
        {
            "text": "This is a test",
            "start": 2.5,
            "end": 4.5,
            "words": [
                {"word": "This", "start": 2.5, "end": 3.0},
                {"word": "is", "start": 3.0, "end": 3.5},
                {"word": "a", "start": 3.5, "end": 4.0},
                {"word": "test", "start": 4.0, "end": 4.5}
            ]
        }
    ]

def test_captioning_service_integration(dummy_video, dummy_transcript):
    service = CaptioningService(output_dir=str(OUTPUT_DIR))
    job_id = "test_job_123"
    
    output_path = service.add_captions(dummy_video, dummy_transcript, job_id)
    
    assert os.path.exists(output_path)
    assert output_path.endswith(f"{job_id}_captioned.mp4")
    
    # Optional: Check file size > 0
    assert os.path.getsize(output_path) > 0

def test_captioning_service_no_words(dummy_video):
    # Test fallback when 'words' key is missing
    transcript = [
        {"text": "Fallback segment", "start": 0.0, "end": 2.0}
    ]
    service = CaptioningService(output_dir=str(OUTPUT_DIR))
    job_id = "test_job_fallback"
    
    output_path = service.add_captions(dummy_video, transcript, job_id)
    
    assert os.path.exists(output_path)
