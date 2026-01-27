"""
Test script for WhisperX API integration.

This test verifies that the API client can connect to the server and parse responses.
NOTE: This test requires the WhisperX API server to be running in Docker.
"""

import os
import sys

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src/viral_cuts'))

from whisperx_client import WhisperXClient


def test_api_healthcheck():
    """Test that the API server is accessible"""
    print("Testing API healthcheck...")
    client = WhisperXClient(base_url="http://localhost:9000")
    
    try:
        result = client.healthcheck()
        print(f"✓ API healthcheck passed: {result}")
        return True
    except Exception as e:
        print(f"✗ API healthcheck failed: {e}")
        return False


def test_transcription_with_sample():
    """Test transcription with a sample audio file if available"""
    print("\nTesting transcription...")
    
    # Look for a test audio file
    test_audio = None
    possible_locations = [
        "../videos_input",
        "../../videos_input",
        "../whisperx-api-server-main/client"
    ]
    
    for loc in possible_locations:
        full_path = os.path.join(os.path.dirname(__file__), loc)
        if os.path.exists(full_path):
            for file in os.listdir(full_path):
                if file.endswith(('.mp3', '.mp4', '.wav', '.m4a')):
                    test_audio = os.path.join(full_path, file)
                    break
        if test_audio:
            break
    
    if not test_audio:
        print("⚠ No test audio file found. Skipping transcription test.")
        print("  Place an audio/video file in videos_input to test transcription.")
        return True
    
    print(f"Using test file: {test_audio}")
    
    client = WhisperXClient(base_url="http://localhost:9000")
    
    try:
        result = client.transcribe(
            audio_path=test_audio,
            language="pt",
            response_format="verbose_json",
            granularities=["segment"],
            align=True,
            diarize=False,  # Disable diarization for faster test
            timeout=600  # Increased timeout for large files
        )
        
        segments = result.get("segments", [])
        print(f"✓ Transcription completed. Found {len(segments)} segments.")
        
        if segments:
            print(f"  First segment: {segments[0].get('text', '')[:50]}...")
        
        return True
        
    except Exception as e:
        print(f"✗ Transcription test failed: {e}")
        return False


if __name__ == "__main__":
    print("WhisperX API Integration Test")
    print("=" * 50)
    print("Make sure the WhisperX API server is running in Docker!")
    print("=" * 50)
    print()
    
    results = []
    
    # Test 1: Healthcheck
    results.append(test_api_healthcheck())
    
    # Test 2: Transcription (optional)
    results.append(test_transcription_with_sample())
    
    print("\n" + "=" * 50)
    if all(results):
        print("✓ All tests passed!")
        sys.exit(0)
    else:
        print("✗ Some tests failed.")
        sys.exit(1)
