"""
Premium Captioning Service

Generate CapCut-style ASS captions with karaoke word highlighting.
Burns subtitles directly into video for maximum compatibility.

Ported from: auto-edit-video/auto_caption.py
"""

import os
import subprocess
import logging
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


# ====== ASS STYLE CONFIGURATION ======
# These match the CapCut-like style from auto-edit-video

ASS_HEADER = """[Script Info]
Title: Premium Captions
ScriptType: v4.00+
WrapStyle: 0
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Prohibition,72,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,0,2,10,10,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

# Color codes in ASS format (BGR)
HIGHLIGHT_COLOR = "&H0045FF&"  # Orange-red (CapCut style)
WHITE_COLOR = "&HFFFFFF&"
BLACK_COLOR = "&H000000&"

# Style settings
MAX_WORDS_PER_LINE = 4
BORDER_NORMAL = 1.5
BORDER_HIGHLIGHT = 5.0
BLUR_HIGHLIGHT = 2.0


class PremiumCaptioningService:
    """
    Generate CapCut-style ASS captions with karaoke word highlighting.
    
    Features:
    - Word-by-word karaoke effect with orange pill highlight
    - Maximum 4 words per line for readability
    - Uppercase styling with professional outline/shadow
    - FFmpeg burn-in for universal playback
    """
    
    def __init__(self, output_dir: str = "videos_output/captioned"):
        """
        Initialize the PremiumCaptioningService.
        
        Args:
            output_dir: Directory to save captioned videos
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"PremiumCaptioningService initialized. Output dir: {self.output_dir}")
    
    @staticmethod
    def _time_to_ass(seconds: float) -> str:
        """Convert seconds to ASS timestamp format (H:MM:SS.cc)"""
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = seconds % 60
        return f"{h}:{m:02d}:{s:05.2f}"
    
    def generate_ass_captions(
        self, 
        transcript: List[Dict], 
        output_path: str,
        margin_v: int = 250
    ) -> str:
        """
        Generate ASS subtitle file with CapCut-style karaoke highlighting.
        
        Args:
            transcript: List of segments with 'words' containing start/end/word
            output_path: Path to save the .ass file
            
        Returns:
            Path to the generated ASS file
        """
        logger.info(f"Generating premium ASS captions from {len(transcript)} segments")
        
        # Flatten all words
        all_words = []
        for seg in transcript:
            if 'words' in seg:
                all_words.extend(seg['words'])
            else:
                # Fallback: split segment text into estimated words
                text = seg.get('text', '')
                words = text.split()
                if words:
                    duration = seg['end'] - seg['start']
                    word_duration = duration / len(words)
                    for i, w in enumerate(words):
                        all_words.append({
                            'word': w,
                            'start': seg['start'] + (i * word_duration),
                            'end': seg['start'] + ((i + 1) * word_duration)
                        })
        
        if not all_words:
            logger.warning("No words found for captioning")
            return output_path
        
        # Sort by start time
        all_words.sort(key=lambda w: w.get('start', 0))
        
        # Build ASS events
        events = []
        
        # Tags for styling
        highlight_tag = f"{{\\1c{WHITE_COLOR}}}{{\\3c{HIGHLIGHT_COLOR}}}{{\\bord{BORDER_HIGHLIGHT}}}{{\\blur{BLUR_HIGHLIGHT}}}"
        normal_tag = f"{{\\1c{WHITE_COLOR}}}{{\\3c{BLACK_COLOR}}}{{\\bord{BORDER_NORMAL}}}{{\\blur0}}"
        
        # Process in chunks of MAX_WORDS_PER_LINE
        for chunk_start in range(0, len(all_words), MAX_WORDS_PER_LINE):
            chunk = all_words[chunk_start:chunk_start + MAX_WORDS_PER_LINE]
            
            if not chunk:
                continue
            
            # Get chunk texts (uppercase, cleaned)
            chunk_texts = [w.get('word', '').strip().upper() for w in chunk]
            
            # For each word in the chunk, create a highlight event
            for j, word_obj in enumerate(chunk):
                w_start = word_obj.get('start', 0)
                w_end = word_obj.get('end', 0)
                
                # Build display text with current word highlighted
                display_parts = []
                for k, text_part in enumerate(chunk_texts):
                    if k == j:
                        display_parts.append(f"{highlight_tag}{text_part}{normal_tag}")
                    else:
                        display_parts.append(text_part)
                
                final_text = " ".join(display_parts)
                
                # Extend end time if next word is close
                abs_idx = chunk_start + j
                if abs_idx < len(all_words) - 1:
                    next_start = all_words[abs_idx + 1].get('start', 0)
                    if next_start - w_end < 0.5:  # Gap tolerance
                        w_end = next_start
                
                # Ensure a minimum duration for the highlight (e.g. 0.2s)
                # This prevents "flickering" if a word is extremely short
                fixed_duration = max(0.2, w_end - w_start)
                w_end = w_start + fixed_duration
                
                # Format times
                start_str = self._time_to_ass(w_start)
                end_str = self._time_to_ass(w_end)
                
                # Create ASS dialogue line with current margin_v
                event = f"Dialogue: 0,{start_str},{end_str},Default,,0,0,{margin_v},,{final_text}"
                events.append(event)
        
        # Write ASS file
        ass_content = ASS_HEADER + "\n".join(events)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(ass_content)
        
        logger.info(f"Generated ASS file with {len(events)} caption events: {output_path}")
        return output_path
    
    def burn_captions(
        self, 
        video_path: str, 
        ass_path: str, 
        output_path: str
    ) -> str:
        """
        Burn ASS subtitles into video using FFmpeg.
        
        Args:
            video_path: Input video path
            ass_path: Path to ASS subtitle file
            output_path: Output video path
            
        Returns:
            Path to the captioned video
        """
        logger.info(f"Burning captions into {video_path}")
        
        # Normalize paths for FFmpeg (use forward slashes)
        ass_norm = os.path.abspath(ass_path).replace("\\", "/")
        
        # Escape special characters for FFmpeg filter
        ass_escaped = ass_norm.replace(":", "\\:")
        
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", f"subtitles='{ass_escaped}'",
            "-c:a", "copy",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "23",
            "-pix_fmt", "yuv420p",
            output_path
        ]
        
        logger.info(f"FFmpeg command: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            logger.info(f"Captions burned successfully: {output_path}")
            return output_path
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg failed: {e.stderr}")
            raise RuntimeError(f"Failed to burn captions: {e}")
    
    def process_with_premium_captions(
        self, 
        video_path: str, 
        transcript: List[Dict], 
        job_id: str,
        cleanup_ass: bool = True
    ) -> str:
        """
        Complete pipeline: Generate ASS captions and burn into video.
        
        Args:
            video_path: Input video path
            transcript: Transcript with word timestamps
            job_id: Job ID for naming
            cleanup_ass: Remove temporary ASS file after burning (default: True)
            
        Returns:
            Path to the final captioned video
        """
        logger.info(f"Processing premium captions for job {job_id}")
        
        # Generate paths
        video_stem = Path(video_path).stem
        ass_path = str(self.output_dir / f"{video_stem}_{job_id}.ass")
        output_path = str(self.output_dir / f"{video_stem}_premium_captioned.mp4")
        
        try:
            # Determine margin_v based on layout (could be passed in)
            # Default for 9:16 is 250
            margin_v = 250
            
            # Step 1: Generate ASS file
            self.generate_ass_captions(transcript, ass_path, margin_v=margin_v)
            
            # Step 2: Burn into video
            result = self.burn_captions(video_path, ass_path, output_path)
            
            # Step 3: Cleanup ASS file if requested
            if cleanup_ass and os.path.exists(ass_path):
                os.remove(ass_path)
                logger.info(f"Cleaned up temporary ASS file: {ass_path}")
            
            return result
            
        except Exception as e:
            logger.error(f"Premium captioning failed: {e}")
            raise
    
    def add_captions(
        self, 
        video_path: str, 
        transcript: List[Dict], 
        job_id: str
    ) -> str:
        """
        Compatibility method matching CaptioningService interface.
        
        Args:
            video_path: Input video path
            transcript: Transcript with word timestamps
            job_id: Job ID for naming
            
        Returns:
            Path to captioned video
        """
        return self.process_with_premium_captions(video_path, transcript, job_id)
