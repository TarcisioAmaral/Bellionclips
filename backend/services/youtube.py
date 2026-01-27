import os
import time
import re
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def extract_video_id(url: str) -> str:
    """Extract video ID from various YouTube URL formats"""
    patterns = [
        r'(?:v=|/v/|youtu\.be/)([a-zA-Z0-9_-]{11})',
        r'(?:embed/)([a-zA-Z0-9_-]{11})',
        r'(?:shorts/)([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


class YouTubeDownloader:
    """Service for downloading YouTube videos using pytubefix (no auth required)"""
    
    # Clients to try in order of preference
    CLIENTS_TO_TRY = ['WEB', 'ANDROID', 'IOS', 'WEB_EMBED', 'WEB_MUSIC', 'ANDROID_MUSIC']
    
    def __init__(self, output_dir: str = "../videos_output/raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def download_video(self, url: str) -> str:
        """
        Download a YouTube video with robust retry mechanism.
        Tries multiple clients until one works.
        """
        from pytubefix import YouTube
        from pytubefix.cli import on_progress
        
        video_id = extract_video_id(url)
        if not video_id:
            raise ValueError(f"Could not extract video ID from URL: {url}")
        
        logger.info(f"Downloading video from: {url} (ID: {video_id})")
        
        last_error = None
        
        # Try each client until one works
        for client in self.CLIENTS_TO_TRY:
            try:
                logger.info(f"Trying client: {client}")
                
                # Create YouTube object with the current client
                yt = YouTube(url, client=client, on_progress_callback=on_progress)
                
                # Try to access title to verify connection works
                title = yt.title
                logger.info(f"Video title: {title}")
                logger.info(f"Video duration: {yt.length} seconds")
                
                # Get the best stream
                stream = self._get_best_stream(yt)
                
                if not stream:
                    logger.warning(f"No suitable stream found with {client}")
                    continue
                
                logger.info(f"Selected stream: {stream.resolution} ({stream.mime_type})")
                
                # Download
                output_filename = f"{video_id}.mp4"
                output_path = self.output_dir / output_filename
                
                if output_path.exists():
                    os.remove(output_path)
                
                downloaded_path = stream.download(
                    output_path=str(self.output_dir),
                    filename=output_filename
                )
                
                final_path = self._wait_for_file(Path(downloaded_path), video_id)
                logger.info(f"Video downloaded successfully with {client}: {final_path}")
                return str(final_path)
                
            except Exception as e:
                error_msg = str(e)
                logger.warning(f"Client {client} failed: {error_msg}")
                last_error = e
                
                # If it's a bot detection or 403 error, try next client
                if '403' in error_msg or 'bot' in error_msg.lower():
                    continue
                    
                # For other errors, also try next client
                continue
        
        # All clients failed
        logger.error(f"All clients failed. Last error: {last_error}")
        raise last_error or ValueError("All download attempts failed")
    
    def _get_best_stream(self, yt):
        """Get the best available stream"""
        # Try progressive first (has audio included)
        stream = yt.streams.filter(
            progressive=True, 
            file_extension='mp4'
        ).order_by('resolution').desc().first()
        
        if stream:
            return stream
        
        # Fallback to any MP4
        stream = yt.streams.filter(
            file_extension='mp4'
        ).order_by('resolution').desc().first()
        
        if stream:
            return stream
        
        # Last resort: any stream
        return yt.streams.first()
    
    def _wait_for_file(self, expected_path: Path, video_id: str, max_retries: int = 10) -> Path:
        """Wait for the file to become available"""
        if expected_path.exists():
            for attempt in range(max_retries):
                try:
                    with open(expected_path, 'rb') as f:
                        f.read(1)
                    return expected_path
                except (PermissionError, OSError):
                    logger.info(f"File locked, waiting... ({attempt + 1}/{max_retries})")
                    time.sleep(1)
        
        for attempt in range(max_retries):
            for file in self.output_dir.glob(f"{video_id}.*"):
                if file.suffix in ['.mp4', '.webm', '.mkv']:
                    try:
                        with open(file, 'rb') as f:
                            f.read(1)
                        return file
                    except (PermissionError, OSError):
                        continue
            logger.info(f"Waiting for video file... ({attempt + 1}/{max_retries})")
            time.sleep(1)
        
        raise FileNotFoundError(f"Downloaded video not found at {expected_path}")
    
    def cleanup(self, file_path: str):
        """Delete a downloaded video file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to cleanup file {file_path}: {e}")
