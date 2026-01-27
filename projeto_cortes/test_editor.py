from moviepy.video.io.VideoFileClip import VideoFileClip
import os

# Use one of the input videos
video_path = r"c:\Users\Oasis\Desktop\projetos\BELLION\OpusClip-COPY\pipes\projeto_cortes\videos_input\COMO A CULTURA ORGANIZACIONAL MUDA TUDO NA EMPRESA (Wilson Sá)  O Padrinho Podcast #051.mp4"

if not os.path.exists(video_path):
    print(f"Video not found: {video_path}")
    exit(1)

print(f"Testing with video: {video_path}")

try:
    clip = VideoFileClip(video_path)
    print("VideoFileClip created successfully")
    print(f"Type: {type(clip)}")
    
    print("Checking for 'subclipped'...")
    if hasattr(clip, 'subclipped'):
        print("Has subclipped")
        sub = clip.subclipped(0, 10)
        print("Subclipped successful")
    else:
        print("No subclipped attribute")
        print("Dir:", dir(clip))

    print("Checking for 'image_transform'...")
    if hasattr(clip, 'image_transform'):
        print("Has image_transform")
    else:
        print("No image_transform attribute")

    print("Checking for 'resized'...")
    if hasattr(clip, 'resized'):
        print("Has resized")
    else:
        print("No resized attribute")
        
    clip.close()

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
