from moviepy.video.io.VideoFileClip import VideoFileClip
import inspect

print("MoviePy Version:")
import moviepy
print(moviepy.__version__)

print("\nVideoFileClip attributes:")
try:
    # Create a dummy object or just inspect the class
    for attr in dir(VideoFileClip):
        print(attr)
except Exception as e:
    print(e)
