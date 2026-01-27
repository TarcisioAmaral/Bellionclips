"""
Silence Removal Service

Removes silence from video clips using existing WhisperX transcription data.
NO additional Whisper model required - uses word timestamps from transcription.

Ported from: auto-edit-video/remove_silence.py
Adapted for: WhisperX-based architecture
"""

import os
import subprocess
import re
import logging
from typing import List, Dict, Tuple, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class SilenceRemovalService:
    """
    Remove silence from video clips using existing transcription data.
    
    This service does NOT require loading a Whisper model - it reuses
    word timestamps from the existing WhisperX transcription.
    """
    
    def __init__(self, output_dir: str = "videos_output/silence_removed"):
        """
        Initialize the SilenceRemovalService.
        
        Args:
            output_dir: Directory to save silence-removed videos
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"SilenceRemovalService initialized. Output dir: {self.output_dir}")
    
    def compute_speech_intervals(
        self, 
        transcript: List[Dict], 
        padding: float = 0.25, 
        min_gap: float = 0.5
    ) -> List[Tuple[float, float]]:
        """
        Compute speech intervals from existing transcript word timestamps.
        
        This is the key insight: WhisperX already provides word-level timestamps.
        We simply identify gaps between words to find silence regions.
        
        Args:
            transcript: List of segments with 'words' containing start/end timestamps
            padding: Padding in seconds to add around speech (default: 0.25s)
            min_gap: Minimum gap in seconds to be considered silence (default: 0.5s)
            
        Returns:
            List of (start, end) tuples representing speech intervals to KEEP
        """
        # Flatten all words from all segments
        all_words = []
        for seg in transcript:
            if 'words' in seg:
                all_words.extend(seg['words'])
            else:
                # Fallback: treat whole segment as a word
                all_words.append({
                    'word': seg.get('text', ''),
                    'start': seg['start'],
                    'end': seg['end']
                })
        
        if not all_words:
            logger.warning("No words found in transcript, returning empty intervals")
            return []
        
        # Sort by start time
        all_words.sort(key=lambda w: w.get('start', 0))
        
        logger.info(f"Computing speech intervals from {len(all_words)} words")
        
        keep_intervals = []
        
        # Start first interval with padding
        current_start = max(0, all_words[0]['start'] - padding)
        current_end = all_words[0]['end'] + padding
        
        for i in range(1, len(all_words)):
            word = all_words[i]
            word_start = word.get('start', 0) - padding
            word_end = word.get('end', 0) + padding
            
            # If this word overlaps or is close to current interval
            if word_start <= current_end + min_gap:
                # Extend current interval
                current_end = max(current_end, word_end)
            else:
                # Gap detected - save current interval and start new one
                keep_intervals.append((current_start, current_end))
                current_start = word_start
                current_end = word_end
        
        # Add final interval
        keep_intervals.append((current_start, current_end))
        
        logger.info(f"Found {len(keep_intervals)} speech intervals to keep")
        return keep_intervals
    
    def detect_silence_ffmpeg(
        self, 
        video_path: str, 
        threshold_db: int = -40, 
        min_duration: float = 0.5
    ) -> List[Tuple[float, float]]:
        """
        Fallback: Detect speech intervals using FFmpeg volume-based detection.
        
        Use this when transcript is not available or as secondary validation.
        
        Args:
            video_path: Path to video file
            threshold_db: Volume threshold in dB (default: -40)
            min_duration: Minimum silence duration in seconds (default: 0.5)
            
        Returns:
            List of (start, end) tuples for speech intervals
        """
        logger.info(f"Detecting silence with FFmpeg (threshold: {threshold_db}dB)")
        
        cmd = [
            "ffmpeg", "-i", video_path,
            "-af", f"silencedetect=noise={threshold_db}dB:d={min_duration}",
            "-f", "null", "-"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', check=True)
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg silence detection failed: {e}")
            return []
        
        output = result.stderr
        silence_starts = []
        silence_ends = []
        
        for line in output.splitlines():
            if "silence_start" in line:
                match = re.search(r"silence_start: ([\d\.]+)", line)
                if match:
                    silence_starts.append(float(match.group(1)))
            elif "silence_end" in line:
                match = re.search(r"silence_end: ([\d\.]+)", line)
                if match:
                    silence_ends.append(float(match.group(1)))
        
        # Get total duration
        duration_cmd = ["ffmpeg", "-i", video_path]
        dur_res = subprocess.run(duration_cmd, capture_output=True, text=True, encoding='utf-8')
        dur_match = re.search(r"Duration: (\d{2}):(\d{2}):(\d{2}\.\d{2})", dur_res.stderr)
        
        if not dur_match:
            logger.warning("Could not determine video duration")
            return []
        
        h, m, s = dur_match.groups()
        total_duration = float(h) * 3600 + float(m) * 60 + float(s)
        
        # Convert silence intervals to speech (keep) intervals
        keep_intervals = []
        current_time = 0.0
        
        # Handle edge case: silence at start
        if silence_ends and (not silence_starts or silence_starts[0] > silence_ends[0]):
            silence_starts.insert(0, 0.0)
        
        for start, end in zip(silence_starts, silence_ends):
            if start > current_time:
                keep_intervals.append((current_time, start))
            current_time = end
        
        if current_time < total_duration:
            keep_intervals.append((current_time, total_duration))
        
        logger.info(f"FFmpeg detected {len(keep_intervals)} speech intervals")
        return keep_intervals
    
    def adjust_transcript_timestamps(
        self, 
        transcript: List[Dict], 
        keep_intervals: List[Tuple[float, float]]
    ) -> List[Dict]:
        """
        Adjust transcript timestamps to match the silence-removed video.
        
        Args:
            transcript: Original transcript segments
            keep_intervals: The speech intervals that were KEPT
            
        Returns:
            Updated transcript with shifted timestamps
        """
        if not keep_intervals:
            return transcript
            
        # Cumulative duration of speech kept before each interval
        cumulative_speech = [0.0]
        for i in range(len(keep_intervals) - 1):
            duration = keep_intervals[i][1] - keep_intervals[i][0]
            cumulative_speech.append(cumulative_speech[-1] + duration)
            
        logger.info(f"Adjusting timestamps for {len(transcript)} segments across {len(keep_intervals)} intervals")
        
        adjusted_transcript = []
        
        for seg in transcript:
            seg_start = seg['start']
            seg_end = seg['end']
            
            # Find which keep_interval this segment belongs to (based on midpoint to be safe)
            midpoint = (seg_start + seg_end) / 2
            
            interval_idx = -1
            for i, (interval_start, interval_end) in enumerate(keep_intervals):
                if interval_start <= midpoint <= interval_end:
                    interval_idx = i
                    break
            
            if interval_idx == -1:
                # Segment is in a removed silence area, skip it or clamp it
                logger.warning(f"Segment starting at {seg_start:.2f} is in a removed silence zone, skipping")
                continue
                
            # Shift timestamps
            shift = cumulative_speech[interval_idx] - keep_intervals[interval_idx][0]
            
            new_seg = seg.copy()
            new_seg['start'] = max(0.0, seg_start + shift)
            new_seg['end'] = seg_end + shift
            
            # Also adjust words
            if 'words' in seg:
                new_words = []
                for word in seg['words']:
                    w_start = word['start']
                    w_end = word['end']
                    w_mid = (w_start + w_end) / 2
                    
                    # Find interval for this word
                    w_interval_idx = -1
                    for i, (is_start, is_end) in enumerate(keep_intervals):
                        if is_start <= w_mid <= is_end:
                            w_interval_idx = i
                            break
                    
                    if w_interval_idx != -1:
                        w_shift = cumulative_speech[w_interval_idx] - keep_intervals[w_interval_idx][0]
                        new_word = word.copy()
                        new_word['start'] = max(0.0, w_start + w_shift)
                        new_word['end'] = w_end + w_shift
                        new_words.append(new_word)
                new_seg['words'] = new_words
                
            adjusted_transcript.append(new_seg)
            
        logger.info(f"Transcript adjusted: {len(adjusted_transcript)} segments remaining after silence removal")
        return adjusted_transcript

    def remove_silence(
        self, 
        video_path: str, 
        output_path: Optional[str] = None,
        transcript: Optional[List[Dict]] = None,
        method: str = "transcript",
        padding: float = 0.25,
        min_gap: float = 0.5
    ) -> Tuple[str, Optional[List[Dict]]]:
        """
        Remove silence from a video clip and adjust transcript if provided.
        
        Args:
            video_path: Path to input video
            output_path: Path for output video (auto-generated if None)
            transcript: Transcript data with word timestamps (for 'transcript' method)
            method: Detection method - 'transcript' (default) or 'volume'
            padding: Padding around speech segments (default: 0.25s)
            min_gap: Minimum gap to consider as silence (default: 0.5s)
            
        Returns:
            Tuple of (Path to the silence-removed video, Updated transcript)
        """
        logger.info(f"Removing silence from {video_path} using method: {method}")
        
        # Compute intervals based on method
        if method == "transcript" and transcript:
            keep_intervals = self.compute_speech_intervals(transcript, padding, min_gap)
        else:
            if method == "transcript" and not transcript:
                logger.warning("Transcript not provided, falling back to volume method")
            keep_intervals = self.detect_silence_ffmpeg(video_path)
        
        if not keep_intervals:
            logger.warning("No speech intervals found, returning original file")
            return video_path
        
        # Generate output path if not provided
        if output_path is None:
            base = Path(video_path).stem
            output_path = str(self.output_dir / f"{base}_no_silence.mp4")
        
        # Build FFmpeg filter_complex for concatenation
        filter_str = ""
        concat_str = ""
        
        for i, (start, end) in enumerate(keep_intervals):
            filter_str += f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS[v{i}];"
            filter_str += f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS[a{i}];"
            concat_str += f"[v{i}][a{i}]"
        
        concat_str += f"concat=n={len(keep_intervals)}:v=1:a=1[outv][outa]"
        full_filter = filter_str + concat_str
        
        logger.info(f"Rendering silence-removed video with {len(keep_intervals)} segments")
        
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-filter_complex", full_filter,
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k",
            "-pix_fmt", "yuv420p",  # Browser compatibility
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Silence removed successfully: {output_path}")
            
            # Adjust transcript if provided
            updated_transcript = None
            if transcript:
                updated_transcript = self.adjust_transcript_timestamps(transcript, keep_intervals)
                
            return output_path, updated_transcript
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg rendering failed: {e.stderr.decode() if e.stderr else e}")
            raise RuntimeError(f"Failed to remove silence: {e}")
    
    def remove_silence_inplace(
        self, 
        video_path: str, 
        transcript: Optional[List[Dict]] = None
    ) -> Tuple[str, Optional[List[Dict]]]:
        """
        Remove silence and replace original file, returning adjusted transcript.
        
        Args:
            video_path: Path to video (will be replaced)
            transcript: Transcript data with word timestamps
            
        Returns:
            Tuple of (Path, Updated transcript)
        """
        temp_output = str(Path(video_path).with_suffix('.tmp.mp4'))
        
        try:
            _, updated_transcript = self.remove_silence(video_path, temp_output, transcript)
            
            # Replace original with processed version
            os.replace(temp_output, video_path)
            logger.info(f"Replaced original with silence-removed version: {video_path}")
            
            return video_path, updated_transcript
        except Exception as e:
            # Clean up temp file if exists
            if os.path.exists(temp_output):
                os.remove(temp_output)
            raise e
