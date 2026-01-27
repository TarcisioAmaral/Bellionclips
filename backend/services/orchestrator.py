import os
import sys
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import shutil

# Add parent directories to path to import other projects
BACKEND_DIR = Path(__file__).resolve().parent.parent
PIPES_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(PIPES_DIR / "projeto_cortes" / "src"))
sys.path.insert(0, str(PIPES_DIR / "projeto_cortes" / "src" / "viral_cuts"))
# Note: projeto_captions is NOT added to global sys.path to avoid namespace conflicts (transcriber.py)
# It is loaded dynamically in _run_projeto_captions using importlib

logger = logging.getLogger(__name__)


class ProcessingOrchestrator:
    """
    Orchestrates the complete video processing pipeline:
    1. Download YouTube video
    2. Run projeto_cortes (transcription + viral cuts + SEO)
    3. Run projeto_captions (add subtitles to each cut)
    4. Return results
    """
    
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    async def process_video(self, video_path: str) -> Dict[str, Any]:
        """
        Process a video through the complete pipeline
        
        Args:
            video_path: Path to the downloaded video file
            
        Returns:
            Dict containing clip information and file paths
        """
        try:
            logger.info(f"Starting processing pipeline for: {video_path}")
            
            # Step 1: Run projeto_cortes to generate viral cuts
            logger.info("Step 1: Running projeto_cortes for viral clip generation...")
            cuts_result = await self._run_projeto_cortes(video_path)
            
            # Step 2: Run projeto_captions on each generated cut
            logger.info("Step 2: Running projeto_captions for subtitle generation...")
            captioned_clips = await self._run_projeto_captions(cuts_result)
            
            logger.info(f"Processing complete! Generated {len(captioned_clips)} clips")
            
            return {
                "clips": captioned_clips,
                "total": len(captioned_clips)
            }
            
        except Exception as e:
            logger.error(f"Error in processing pipeline: {e}")
            raise
    
    async def _run_projeto_cortes(self, video_path: str) -> Dict[str, Any]:
        """
        Run projeto_cortes to generate viral clips
        
        Returns:
            Dict with clips data and file paths
        """
        try:
            # Import the viral_cuts module
            from viral_cuts.main import process_video_for_api
            
            # Call the processing function
            result = process_video_for_api(video_path)
            
            return result
            
        except ImportError as e:
            logger.error(f"Failed to import projeto_cortes: {e}")
            raise Exception(f"projeto_cortes not properly configured: {e}")
        except Exception as e:
            logger.error(f"Error running projeto_cortes: {e}")
            raise
    
    async def _run_projeto_captions(self, cuts_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Run projeto_captions to add subtitles to each cut
        
        Args:
            cuts_result: Result from projeto_cortes containing clip paths and SRT files
            
        Returns:
            List of dicts with captioned clip information
        """
        try:
            # Import caption modules using importlib to avoid package-level imports
            import importlib.util
            import sys
            
            # Load caption_renderer module directly
            caption_renderer_path = PIPES_DIR / "projeto_captions" / "caption_renderer.py"
            spec = importlib.util.spec_from_file_location("caption_renderer", caption_renderer_path)
            caption_renderer_module = importlib.util.module_from_spec(spec)
            sys.modules["caption_renderer"] = caption_renderer_module
            spec.loader.exec_module(caption_renderer_module)
            CaptionRenderer = caption_renderer_module.CaptionRenderer
            
            # Load config module directly
            config_path = PIPES_DIR / "projeto_captions" / "config.py"
            spec = importlib.util.spec_from_file_location("config", config_path)
            config_module = importlib.util.module_from_spec(spec)
            sys.modules["config"] = config_module
            spec.loader.exec_module(config_module)
            CAPTION_STYLE = config_module.CAPTION_STYLE
            ANIMATION_CONFIG = config_module.ANIMATION_CONFIG
            VIDEO_CONFIG = config_module.VIDEO_CONFIG
            
            captioned_clips = []
            
            for clip_data in cuts_result.get("clips", []):
                video_path = clip_data.get("video_path")
                srt_path = clip_data.get("srt_path")
                
                if not video_path or not os.path.exists(video_path):
                    logger.warning(f"Video not found: {video_path}")
                    continue
                
                # Generate output path for captioned video
                video_file = Path(video_path)
                output_path = self.output_dir / f"{video_file.stem}_captioned{video_file.suffix}"
                
                # Apply captions if SRT exists
                if srt_path and os.path.exists(srt_path):
                    logger.info(f"Adding captions to: {video_file.name}")
                    
                    # Parse SRT and render captions
                    renderer = CaptionRenderer(
                        video_path=str(video_path),
                        style=CAPTION_STYLE,
                        animation=ANIMATION_CONFIG
                    )
                    
                    # Read SRT content
                    with open(srt_path, 'r', encoding='utf-8') as f:
                        srt_content = f.read()
                    
                    # Parse and render
                    words_data = self._parse_srt_to_words(srt_content)
                    renderer.render(words_data, str(output_path), VIDEO_CONFIG)
                    
                    # Copy captioned video to output
                    final_path = output_path
                else:
                    # No SRT, just copy the original cut
                    logger.warning(f"No SRT found for {video_file.name}, using uncaptioned version")
                    final_path = self.output_dir / video_file.name
                    shutil.copy2(video_path, final_path)
                
                # Create clip entry
                captioned_clip = {
                    **clip_data,
                    "captioned_video_path": str(final_path),
                    "has_captions": srt_path is not None
                }
                
                captioned_clips.append(captioned_clip)
            
            return captioned_clips
            
        except ImportError as e:
            logger.error(f"Failed to import projeto_captions: {e}")
            raise Exception(f"projeto_captions not properly configured: {e}")
        except Exception as e:
            logger.error(f"Error running projeto_captions: {e}")
            raise
    
    def _parse_srt_to_words(self, srt_content: str) -> List[Dict[str, Any]]:
        """
        Parse SRT content into word-level timing data
        
        Args:
            srt_content: SRT file content
            
        Returns:
            List of word dictionaries with timing
        """
        words = []
        lines = srt_content.strip().split('\n\n')
        
        for block in lines:
            parts = block.split('\n')
            if len(parts) >= 3:
                # Parse timing: 00:00:01,000 --> 00:00:03,000
                timing = parts[1]
                times = timing.split(' --> ')
                if len(times) == 2:
                    start = self._srt_time_to_seconds(times[0])
                    end = self._srt_time_to_seconds(times[1])
                    
                    # Text is in parts[2] and possibly parts[3+]
                    text = ' '.join(parts[2:])
                    
                    # Split into words and distribute timing
                    text_words = text.split()
                    word_duration = (end - start) / max(len(text_words), 1)
                    
                    for i, word in enumerate(text_words):
                        words.append({
                            "word": word,
                            "start": start + (i * word_duration),
                            "end": start + ((i + 1) * word_duration)
                        })
        
        return words
    
    def _srt_time_to_seconds(self, time_str: str) -> float:
        """Convert SRT timestamp to seconds"""
        # Format: 00:00:01,000
        time_str = time_str.replace(',', '.')
        parts = time_str.split(':')
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
        
        return hours * 3600 + minutes * 60 + seconds
