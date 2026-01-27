from moviepy.video.io.VideoFileClip import VideoFileClip
try:
    from moviepy.editor import ColorClip
except ImportError:
    pass

print("Checking VideoFileClip attributes...")
try:
    # Create a dummy clip if possible, or just check class
    print(f"Has subclipped: {hasattr(VideoFileClip, 'subclipped')}")
    print(f"Has subclip: {hasattr(VideoFileClip, 'subclip')}")
    print(f"Has cropped: {hasattr(VideoFileClip, 'cropped')}")
    print(f"Has crop: {hasattr(VideoFileClip, 'crop')}")
    print(f"Has resized: {hasattr(VideoFileClip, 'resized')}")
    print(f"Has resize: {hasattr(VideoFileClip, 'resize')}")
except Exception as e:
    print(f"Error: {e}")

import moviepy
print(f"MoviePy Version: {moviepy.__version__}")
