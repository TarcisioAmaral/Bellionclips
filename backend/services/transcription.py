import os
import sys
import logging
from typing import Dict, List, Optional
from pathlib import Path

# Add project root to path to allow importing from projeto_cortes
# Assuming backend is at pipes/backend and projeto_cortes is at pipes/projeto_cortes
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

try:
    from projeto_cortes.src.viral_cuts.transcriber import Transcriber
except ImportError:
    # Fallback or error handling if the module is not found
    # This might happen if the path structure is different than expected
    logging.error("Could not import Transcriber from projeto_cortes. Check python path.")
    Transcriber = None

logger = logging.getLogger(__name__)

class TranscriptionService:
    def __init__(self, output_dir: str = "../videos_output/transcripts"):
        """
        Initialize the TranscriptionService.
        
        Args:
            output_dir: Directory to save transcript files.
        """
        self.output_dir = Path(output_dir)
        self._ensure_output_dir()
        
        # Initialize the Transcriber from projeto_cortes
        # We rely on environment variables for configuration (WHISPERX_API_URL)
        if Transcriber:
            self.transcriber = Transcriber()
        else:
            self.transcriber = None
            logger.warning("Transcriber not initialized due to import error.")

    def _ensure_output_dir(self):
        """Ensure the output directory exists."""
        if not self.output_dir.exists():
            self.output_dir.mkdir(parents=True, exist_ok=True)

    def transcribe_video(self, video_path: str, job_id: str) -> Optional[str]:
        """
        Transcribe a video file and save the result.
        
        Args:
            video_path: Path to the video file.
            job_id: ID of the job (used for filename).
            
        Returns:
            Path to the saved transcript file, or None if failed.
        """
        if not self.transcriber:
            logger.error("Transcriber not available.")
            raise RuntimeError("Transcriber service not available.")

        if not os.path.exists(video_path):
            logger.error(f"Video file not found: {video_path}")
            raise FileNotFoundError(f"Video file not found: {video_path}")

        logger.info(f"Starting transcription for job {job_id} on file {video_path}")
        
        try:
            # Call the existing Transcriber logic
            # Note: The existing Transcriber.transcribe returns a list of segments
            segments = self.transcriber.transcribe(video_path)
            
            if not segments:
                logger.warning(f"No segments returned for {video_path}")
                return None
                
            # Save segments to JSON
            output_file = self.output_dir / f"{job_id}.json"
            import json
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(segments, f, ensure_ascii=False, indent=2)
                
            logger.info(f"Transcription saved to {output_file}")
            return str(output_file)
            
        except Exception as e:
            logger.error(f"Transcription failed for job {job_id}: {e}")
            raise
