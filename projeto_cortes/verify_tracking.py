import sys
import os
import glob

# Add src/viral_cuts to path
sys.path.append(os.path.join(os.getcwd(), "src", "viral_cuts"))

from editor import SmartCropper

def verify_tracking():
    print("Initializing SmartCropper...")
    cropper = SmartCropper()
    
    # Find a video
    input_dir = os.path.join(os.getcwd(), "videos_input")
    videos = glob.glob(os.path.join(input_dir, "*.mp4"))
    
    if not videos:
        print("No videos found in videos_input")
        return
        
    video_path = videos[0]
    print(f"Testing with video: {video_path}")
    
    output_path = "test_output_tracking.mp4"
    
    # Process a short segment (e.g., 10 seconds)
    # Choose a segment where there might be movement or a face
    start_time = 60
    end_time = 70
    
    print(f"Processing segment {start_time}-{end_time}...")
    try:
        cropper.process_video(video_path, output_path, start_time, end_time)
        print("Processing complete.")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify_tracking()
