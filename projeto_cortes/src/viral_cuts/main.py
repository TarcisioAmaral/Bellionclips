import os
import json
import glob
import traceback
from pathlib import Path
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor

# Import our modules
from transcriber import Transcriber
from crew import ViralCutsCrew, SeoCrew
from editor import SmartCropper
from srt_utils import generate_srt_content

# Load environment variables (API keys)
load_dotenv()

# Robust path determination regardless of CWD
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, "../../"))
INPUT_DIR = os.path.join(PROJECT_ROOT, "videos_input")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "videos_output")

def run_seo_task(seo_crew, clip_transcript, output_path):
    """Helper to run SEO task in a separate thread"""
    try:
        print(f"Starting SEO generation for {os.path.basename(output_path)}...")
        inputs = {'clip_transcript': clip_transcript}
        result = seo_crew.crew().kickoff(inputs=inputs)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(str(result))
            
        print(f"SEO Copy generated: {output_path}")
        return str(result)
    except Exception as e:
        print(f"Failed to generate SEO copy for {output_path}: {e}")
        return ""


def process_video_for_api(video_path, output_dir=None):
    """
    Process a single video for API consumption.
    This function wraps the main processing logic to return structured data.
    
    Args:
        video_path: Path to the video file to process
        output_dir: Optional custom output directory
        
    Returns:
        Dict with clips data: {
            'clips': [
                {
                    'title': str,
                    'summary': str,
                    'virality_score': int,
                    'start_time': str,
                    'end_time': str,
                    'duration': str,
                    'duration_seconds': float,
                    'video_path': str,
                    'srt_path': str,
                    'transcription': str,
                    'description': str,
                    'hashtags': str
                }
            ]
        }
    """
    # Use provided output_dir or default
    if output_dir is None:
        output_dir = OUTPUT_DIR
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize components (same as main)
    print("[API] Initializing components...")
    transcriber = Transcriber()
    cropper = SmartCropper()
    crew = ViralCutsCrew()
    seo_crew = SeoCrew()
    
    video_name = Path(video_path).stem
    clips_data = []
    
    # 1. Transcribe
    print(f"[API] Transcribing video: {video_path}")
    segments = transcriber.transcribe(video_path)
    
    # Format transcript for the agent
    transcript_text = ""
    for seg in segments:
        start = seg['start']
        end = seg['end']
        text = seg['text']
        speaker = seg.get('speaker', 'Unknown')
        transcript_text += f"[{start:.2f} - {end:.2f}] {speaker}: {text}\n"
    
    # 2. Select Clips (CrewAI)
    print("[API] Analyzing content for viral clips with CrewAI...")
    inputs = {'transcript': transcript_text}
    result = crew.crew().kickoff(inputs=inputs)
    
    # Parse result
    cleaned_result = str(result).strip()
    if cleaned_result.startswith("```json"):
        cleaned_result = cleaned_result[7:-3]
    elif cleaned_result.startswith("```"):
        cleaned_result = cleaned_result[3:-3]
    
    try:
        clips_json = json.loads(cleaned_result)
        if isinstance(clips_json, dict) and 'viral_clips' in clips_json:
            clips_list = clips_json['viral_clips']
        elif isinstance(clips_json, list):
            clips_list = clips_json
        else:
            print(f"[API] Unexpected JSON format: {clips_json}")
            return {'clips': []}
    except json.JSONDecodeError as e:
        print(f"[API] Failed to parse CrewAI output: {e}")
        return {'clips': []}
    
    # 3. Edit Clips & Generate SEO
    print(f"[API] Processing {len(clips_list)} clips...")
    for i, clip in enumerate(clips_list):
        try:
            start = float(clip['start_time'])
            end = float(clip['end_time'])
            title = clip.get('title', f"clip_{i+1}")
            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip().replace(' ', '_')
            
            output_filename = f"{video_name}_viral_{i+1}_{safe_title}.mp4"
            output_path = os.path.join(output_dir, output_filename)
            
            # Extract transcript for this clip
            clip_transcript = ""
            for seg in segments:
                if seg['end'] >= start and seg['start'] <= end:
                    clip_transcript += f"{seg['text']} "
            
            # Process video clip
            cropper.process_video(video_path, output_path, start, end)
            print(f"[API] Generated clip: {output_filename}")
            
            # Generate SEO synchronously for API
            seo_description = run_seo_task(
                seo_crew, 
                clip_transcript, 
                os.path.join(output_dir, f"{video_name}_viral_{i+1}_{safe_title}_SEO.txt")
            )
            
            # Generate SRT file
            srt_content = generate_srt_content(segments, start, end)
            srt_filename = f"{video_name}_viral_{i+1}_{safe_title}.srt"
            srt_path = os.path.join(output_dir, srt_filename)
            with open(srt_path, "w", encoding="utf-8") as srt_file:
                srt_file.write(srt_content)
            print(f"[API] SRT saved: {srt_filename}")
            
            # Build clip data
            clip_data = {
                'title': title,
                'summary': clip.get('reasoning', ''),
                'virality_score': clip.get('virality_score', 85),
                'start_time': f"{int(start//60):02d}:{int(start%60):02d}",
                'end_time': f"{int(end//60):02d}:{int(end%60):02d}",
                'duration': f"{int((end-start)//60):02d}:{int((end-start)%60):02d}",
                'duration_seconds': end - start,
                'video_path': output_path,
                'srt_path': srt_path,
                'transcription': clip_transcript.strip(),
                'description': seo_description,
                'hashtags': '#viral #shorts #tiktok'
            }
            
            clips_data.append(clip_data)
            
        except Exception as e:
            print(f"[API] Failed to process clip {i+1}: {e}")
            traceback.print_exc()
    
    print(f"[API] Processing complete! Generated {len(clips_data)} clips")
    return {'clips': clips_data}

def main():
    print("Starting Viral Cuts SaaS Engine...")
    
    # Ensure directories exist
    os.makedirs(INPUT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Find videos
    video_extensions = ['*.mp4', '*.mov', '*.mkv']
    videos = []
    for ext in video_extensions:
        videos.extend(glob.glob(os.path.join(INPUT_DIR, ext)))
    
    if not videos:
        print(f"No videos found in {INPUT_DIR}")
        return

    # Initialize components
    try:
        print("Initializing Transcriber...")
        transcriber = Transcriber()
        print("Transcriber initialized successfully!")
        
        print("Initializing SmartCropper...")
        cropper = SmartCropper()
        print("SmartCropper initialized successfully!")
        
        print("Initializing ViralCutsCrew...")
        crew = ViralCutsCrew()
        print("ViralCutsCrew initialized successfully!")
        
        print("Initializing SeoCrew...")
        seo_crew = SeoCrew()
        print("SeoCrew initialized successfully!")
    except Exception as e:
        print(f"Error initializing components: {e}")
        traceback.print_exc()
        return

    # Thread pool for SEO tasks
    seo_executor = ThreadPoolExecutor(max_workers=3)

    for video_path in videos:
        print(f"\nProcessing {video_path}...")
        video_name = Path(video_path).stem
        
        # 1. Transcribe
        try:
            # User specified no HF token needed
            segments = transcriber.transcribe(video_path)
            
            # Format transcript for the agent
            transcript_text = ""
            for seg in segments:
                start = seg['start']
                end = seg['end']
                text = seg['text']
                speaker = seg.get('speaker', 'Unknown')
                transcript_text += f"[{start:.2f} - {end:.2f}] {speaker}: {text}\n"
                
        except Exception as e:
            print(f"Transcription failed: {e}")
            continue

        # 2. Select Clips (CrewAI)
        result = None  # Initialize to avoid NameError in except block
        try:
            print("Analyzing content for viral clips...")
            inputs = {
                'transcript': transcript_text
            }
            
            # Run the crew
            result = crew.crew().kickoff(inputs=inputs)
            print(f"DEBUG: Crew returned type: {type(result)}")
            print(f"DEBUG: Crew result: {result}")
            
            # Parse result - expecting JSON string
            # CrewAI returns a string, we need to parse it
            # It might be wrapped in markdown code blocks
            cleaned_result = str(result).strip()
            if cleaned_result.startswith("```json"):
                cleaned_result = cleaned_result[7:-3]
            elif cleaned_result.startswith("```"):
                cleaned_result = cleaned_result[3:-3]
            
            print(f"DEBUG: Cleaned result: {cleaned_result}")
                
            clips_data = json.loads(cleaned_result)
            print(f"DEBUG: Parsed clips_data type: {type(clips_data)}")
            print(f"DEBUG: Parsed clips_data: {clips_data}")
            
            if not isinstance(clips_data, list):
                # Handle case where it might be a dict with a key
                if isinstance(clips_data, dict) and 'clips' in clips_data:
                    clips_data = clips_data['clips']
                else:
                    print("Unexpected JSON format from agent")
                    print(f"Raw output: {result}")
                    continue
                    
        except Exception as e:
            print(f"Clip selection failed: {e}")
            if result is not None:
                print(f"Raw output: {result}")
            traceback.print_exc()
            continue

        # 3. Edit Clips & Generate SEO (Parallel)
        print(f"Found {len(clips_data)} clips. Starting editing and SEO generation...")
        for i, clip in enumerate(clips_data):
            try:
                start = float(clip['start_time'])
                end = float(clip['end_time'])
                title = clip.get('title', f"clip_{i+1}")
                # Sanitize title for filenames
                safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip().replace(' ', '_')
                
                output_filename = f"{video_name}_viral_{i+1}_{safe_title}.mp4"
                output_path = os.path.join(OUTPUT_DIR, output_filename)
                
                # Extract transcript for this clip
                clip_transcript = ""
                for seg in segments:
                    if seg['end'] >= start and seg['start'] <= end:
                         clip_transcript += f"{seg['text']} "
                
                # Submit SEO generation task
                seo_filename = f"{video_name}_viral_{i+1}_{safe_title}_SEO.txt"
                seo_path = os.path.join(OUTPUT_DIR, seo_filename)
                seo_executor.submit(run_seo_task, seo_crew, clip_transcript, seo_path)
                
                # Process video clip
                cropper.process_video(video_path, output_path, start, end)
                print(f"Generated clip: {output_filename}")
                
                # Generate metadata file
                metadata_path = os.path.join(OUTPUT_DIR, f"{video_name}_viral_{i+1}_{safe_title}_metadata.txt")
                clip_description = f"{title}: {clip_transcript.strip()[:200]}..."
                clip_hashtags = "#viral #shorts #tiktok"
                with open(metadata_path, "w", encoding="utf-8") as meta_file:
                    meta_file.write(f"Title: {title}\n")
                    meta_file.write(f"Description: {clip_description}\n")
                    meta_file.write(f"Hashtags: {clip_hashtags}\n")
                    meta_file.write(f"Transcription: {clip_transcript.strip()}\n")
                print(f"Metadata saved: {os.path.basename(metadata_path)}")

                # Generate SRT file
                srt_content = generate_srt_content(segments, start, end)
                srt_filename = f"{video_name}_viral_{i+1}_{safe_title}.srt"
                srt_path = os.path.join(OUTPUT_DIR, srt_filename)
                with open(srt_path, "w", encoding="utf-8") as srt_file:
                    srt_file.write(srt_content)
                print(f"SRT saved: {srt_filename}")
                
            except Exception as e:
                print(f"Failed to process clip {i+1}: {e}")

    print("\nVideo processing complete. Waiting for any remaining SEO tasks...")
    seo_executor.shutdown(wait=True)
    print("All processing complete!")

if __name__ == "__main__":
    main()
