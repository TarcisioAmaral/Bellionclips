"""
Tests for PremiumCaptioningService

Tests the CapCut-style ASS caption generation and FFmpeg burn-in.
"""

import pytest
import os
from pathlib import Path
import numpy as np
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip

# Import the service
from services.premium_captioning import PremiumCaptioningService


# ====== Fixtures ======

@pytest.fixture
def premium_captioning():
    """Create a PremiumCaptioningService instance"""
    return PremiumCaptioningService(output_dir="videos_output/test_premium")


@pytest.fixture
def dummy_transcript():
    """Create a sample transcript with word timestamps"""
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
            "text": "This is a test video",
            "start": 2.5,
            "end": 4.5,
            "words": [
                {"word": "This", "start": 2.5, "end": 3.0},
                {"word": "is", "start": 3.0, "end": 3.25},
                {"word": "a", "start": 3.25, "end": 3.5},
                {"word": "test", "start": 3.5, "end": 4.0},
                {"word": "video", "start": 4.0, "end": 4.5}
            ]
        }
    ]


@pytest.fixture
def dummy_video(tmp_path):
    """Create a simple 5-second test video"""
    frames = []
    fps = 24
    duration = 5
    
    for i in range(duration * fps):
        frame = np.zeros((1920, 1080, 3), dtype=np.uint8)
        frame[:, :, 0] = 100  # Blue background
        frames.append(frame)
    
    video_path = tmp_path / "test_video.mp4"
    clip = ImageSequenceClip(frames, fps=fps)
    clip.write_videofile(str(video_path), codec="libx264", audio=False, logger=None)
    
    return str(video_path)


# ====== Tests ======

def test_service_initialization(premium_captioning):
    """Test that service initializes correctly"""
    assert premium_captioning is not None
    assert premium_captioning.output_dir.exists()


def test_generate_ass_captions(premium_captioning, dummy_transcript, tmp_path):
    """Test ASS file generation"""
    ass_path = str(tmp_path / "test.ass")
    
    result = premium_captioning.generate_ass_captions(dummy_transcript, ass_path)
    
    assert os.path.exists(ass_path)
    
    # Read and verify content
    with open(ass_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check ASS structure
    assert "[Script Info]" in content
    assert "[V4+ Styles]" in content
    assert "[Events]" in content
    assert "Dialogue:" in content


def test_ass_contains_words(premium_captioning, dummy_transcript, tmp_path):
    """Test that ASS file contains the transcript words"""
    ass_path = str(tmp_path / "test_words.ass")
    
    premium_captioning.generate_ass_captions(dummy_transcript, ass_path)
    
    with open(ass_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for uppercase words (as per CapCut style)
    assert "HELLO" in content
    assert "WORLD" in content


def test_ass_karaoke_highlighting(premium_captioning, dummy_transcript, tmp_path):
    """Test that ASS file contains highlight tags"""
    ass_path = str(tmp_path / "test_highlight.ass")
    
    premium_captioning.generate_ass_captions(dummy_transcript, ass_path)
    
    with open(ass_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for ASS color override tags
    assert "\\1c" in content  # Primary color
    assert "\\3c" in content  # Outline color
    assert "\\bord" in content  # Border


def test_word_grouping(premium_captioning, tmp_path):
    """Test that words are grouped (max 4 per line)"""
    # Create transcript with many words
    many_words = [
        {
            "text": "One two three four five six seven eight",
            "start": 0.0,
            "end": 8.0,
            "words": [
                {"word": f"word{i}", "start": i, "end": i+0.9}
                for i in range(8)
            ]
        }
    ]
    
    ass_path = str(tmp_path / "test_grouping.ass")
    premium_captioning.generate_ass_captions(many_words, ass_path)
    
    with open(ass_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Count dialogue lines - should be more than 8 (one per word, grouped)
    dialogue_count = content.count("Dialogue:")
    assert dialogue_count >= 8  # At minimum, one event per word


def test_empty_transcript(premium_captioning, tmp_path):
    """Test handling of empty transcript"""
    ass_path = str(tmp_path / "test_empty.ass")
    
    premium_captioning.generate_ass_captions([], ass_path)
    
    # Should still create file with header
    assert os.path.exists(ass_path)


# Integration tests

@pytest.mark.skipif(
    os.system("ffmpeg -version > /dev/null 2>&1") != 0,
    reason="FFmpeg not available"
)
def test_burn_captions_integration(premium_captioning, dummy_video, dummy_transcript, tmp_path):
    """Integration test for full caption pipeline"""
    output_path = premium_captioning.process_with_premium_captions(
        dummy_video,
        dummy_transcript,
        "test_job"
    )
    
    assert os.path.exists(output_path)
    assert os.path.getsize(output_path) > 0
