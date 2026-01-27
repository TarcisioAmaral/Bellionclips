"""
Quick test script to verify the full pipeline works with WhisperX API.
This will test only the transcription part without running the full viral cuts workflow.
"""

import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src/viral_cuts'))

from transcriber import Transcriber


def test_transcriber():
    """Test the Transcriber class with WhisperX API"""
    print("Testing Transcriber with WhisperX API...")
    print("=" * 60)
    
    # Find a test video
    test_video = None
    videos_input = os.path.join(os.path.dirname(__file__), '../videos_input')
    
    if os.path.exists(videos_input):
        for file in os.listdir(videos_input):
            if file.endswith(('.mp4', '.mov', '.mkv', '.mp3', '.wav')):
                test_video = os.path.join(videos_input, file)
                break
    
    if not test_video:
        print("✗ No test video found in videos_input")
        return False
    
    print(f"Test file: {os.path.basename(test_video)}")
    print(f"File size: {os.path.getsize(test_video) / (1024*1024):.2f} MB")
    print()
    
    try:
        # Initialize transcriber
        transcriber = Transcriber(api_url="http://localhost:9000")
        
        # Transcribe
        print("Starting transcription...")
        segments = transcriber.transcribe(test_video)
        
        # Verify results
        print("\n" + "=" * 60)
        print(f"✓ Transcription successful!")
        print(f"  Total segments: {len(segments)}")
        
        if segments:
            print(f"\nFirst 3 segments:")
            for i, seg in enumerate(segments[:3]):
                print(f"  [{seg['start']:.2f} - {seg['end']:.2f}] {seg.get('speaker', 'Unknown')}: {seg['text'][:50]}...")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Transcription failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\nQuick Pipeline Test - Transcriber Only")
    print("=" * 60)
    
    success = test_transcriber()
    
    print("\n" + "=" * 60)
    if success:
        print("✓ Test passed! WhisperX API integration is working.")
        sys.exit(0)
    else:
        print("✗ Test failed.")
        sys.exit(1)
