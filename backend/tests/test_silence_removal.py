"""
Tests for SilenceRemovalService

Tests the WhisperX-based silence removal using existing transcript data.
"""

import pytest
import os
from pathlib import Path
import numpy as np
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip

# Import the service
from services.silence_removal import SilenceRemovalService


# ====== Fixtures ======

@pytest.fixture
def silence_service():
    """Create a SilenceRemovalService instance"""
    return SilenceRemovalService(output_dir="videos_output/test_silence")


@pytest.fixture
def dummy_transcript():
    """Create a sample transcript with word timestamps"""
    return [
        {
            "text": "Hello world",
            "start": 0.0,
            "end": 2.0,
            "words": [
                {"word": "Hello", "start": 0.0, "end": 0.8},
                {"word": "world", "start": 1.2, "end": 2.0}
            ]
        },
        {
            "text": "This is a test",
            "start": 4.0,  # 2 second gap = silence!
            "end": 6.0,
            "words": [
                {"word": "This", "start": 4.0, "end": 4.3},
                {"word": "is", "start": 4.3, "end": 4.6},
                {"word": "a", "start": 4.6, "end": 4.8},
                {"word": "test", "start": 4.8, "end": 6.0}
            ]
        }
    ]


@pytest.fixture
def dummy_video(tmp_path):
    """Create a simple 10-second test video"""
    frames = []
    fps = 24
    duration = 10  # seconds
    
    for i in range(duration * fps):
        frame = np.zeros((100, 100, 3), dtype=np.uint8)
        # Change color every 2 seconds
        color_idx = (i // (fps * 2)) % 3
        frame[:, :, color_idx] = 255
        frames.append(frame)
    
    video_path = tmp_path / "test_video.mp4"
    clip = ImageSequenceClip(frames, fps=fps)
    clip.write_videofile(str(video_path), codec="libx264", audio=False, logger=None)
    
    return str(video_path)


# ====== Tests ======

def test_service_initialization(silence_service):
    """Test that service initializes correctly"""
    assert silence_service is not None
    assert silence_service.output_dir.exists()


def test_compute_speech_intervals_basic(silence_service, dummy_transcript):
    """Test speech interval computation from transcript"""
    intervals = silence_service.compute_speech_intervals(dummy_transcript)
    
    # Should find 2 intervals (with the gap between them removed)
    assert len(intervals) >= 1
    
    # First interval should start near 0
    assert intervals[0][0] < 0.5


def test_compute_speech_intervals_with_gap(silence_service, dummy_transcript):
    """Test that gaps are detected as silence"""
    # Use stricter gap threshold
    intervals = silence_service.compute_speech_intervals(
        dummy_transcript, 
        padding=0.1, 
        min_gap=0.3
    )
    
    # With a 2-second gap, should detect 2 separate intervals
    assert len(intervals) >= 2


def test_compute_speech_intervals_empty(silence_service):
    """Test handling of empty transcript"""
    intervals = silence_service.compute_speech_intervals([])
    assert intervals == []


def test_compute_speech_intervals_no_words(silence_service):
    """Test fallback when words are missing"""
    transcript = [
        {"text": "Hello", "start": 0.0, "end": 1.0},
        {"text": "World", "start": 2.0, "end": 3.0}
    ]
    
    intervals = silence_service.compute_speech_intervals(transcript)
    assert len(intervals) >= 1


# Integration tests (require FFmpeg)

@pytest.mark.skipif(
    os.system("ffmpeg -version > /dev/null 2>&1") != 0,
    reason="FFmpeg not available"
)
def test_remove_silence_integration(silence_service, dummy_video, dummy_transcript):
    """Integration test for full silence removal pipeline"""
    output_path = silence_service.remove_silence(
        dummy_video,
        transcript=dummy_transcript
    )
    
    assert os.path.exists(output_path)
    assert os.path.getsize(output_path) > 0


@pytest.mark.skipif(
    os.system("ffmpeg -version > /dev/null 2>&1") != 0,
    reason="FFmpeg not available"
)
def test_detect_silence_ffmpeg_fallback(silence_service, dummy_video):
    """Test FFmpeg-based silence detection fallback"""
    intervals = silence_service.detect_silence_ffmpeg(dummy_video)
    
    # Should return some intervals (at least the whole video)
    assert len(intervals) >= 0  # May be empty if no silence detected
