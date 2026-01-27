from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
import logging
import time
from pathlib import Path

from models.schemas import (
    GenerateClipsRequest,
    GenerateClipsResponse,
    ViralClip,
    ClipStatus,
    VideoMetadata,
    ErrorResponse
)
from services.youtube import YouTubeDownloader
from services.orchestrator import ProcessingOrchestrator

router = APIRouter(prefix="/api/clips", tags=["clips"])
logger = logging.getLogger(__name__)

# Initialize services
youtube_dl = YouTubeDownloader()
orchestrator = ProcessingOrchestrator()


@router.post("/generate", response_model=GenerateClipsResponse)
async def generate_clips(request: GenerateClipsRequest, background_tasks: BackgroundTasks):
    """
    Generate viral clips from a YouTube video URL
    
    Process:
    1. Download video from YouTube
    2. Run projeto_cortes (transcription → viral clips → SEO)
    3. Run projeto_captions (add subtitles)
    4. Return clip data
    """
    start_time = time.time()
    video_path = None
    
    try:
        logger.info(f"Received request to generate clips from: {request.video_url}")
        
        # Step 1: Download video
        logger.info("Downloading video from YouTube...")
        video_path = youtube_dl.download_video(str(request.video_url))
        
        # Step 2: Process video through pipeline
        logger.info("Processing video through pipeline...")
        result = await orchestrator.process_video(video_path)
        
        # Step 3: Convert to API response format
        clips = []
        for i, clip_data in enumerate(result.get("clips", [])):
            # Convert to ViralClip model
            clip = ViralClip(
                id=f"clip-{i+1}",
                title=clip_data.get("title", f"Clip {i+1}"),
                summary=clip_data.get("summary", ""),
                viral_score=clip_data.get("virality_score", 85),
                duration=clip_data.get("duration", "0:00"),
                duration_seconds=clip_data.get("duration_seconds", 0),
                start_time=clip_data.get("start_time", "0:00"),
                end_time=clip_data.get("end_time", "0:00"),
                status=ClipStatus.READY,
                video_url=f"/api/clips/video/{Path(clip_data['captioned_video_path']).name}",
                thumbnail_url=clip_data.get("thumbnail_url"),
                metadata=VideoMetadata(
                    title=clip_data.get("title", ""),
                    description=clip_data.get("description", ""),
                    hashtags=clip_data.get("hashtags", ""),
                    transcription=clip_data.get("transcription", ""),
                    virality_score=clip_data.get("virality_score")
                )
            )
            clips.append(clip)
        
        processing_time = time.time() - start_time
        logger.info(f"Processing completed in {processing_time:.2f}s")
        
        # Schedule cleanup in background
        if video_path:
            background_tasks.add_task(youtube_dl.cleanup, video_path)
        
        return GenerateClipsResponse(
            clips=clips,
            total=len(clips),
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Error generating clips: {e}", exc_info=True)
        
        # Cleanup on error
        if video_path:
            youtube_dl.cleanup(video_path)
        
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate clips: {str(e)}"
        )


@router.get("/video/{filename}")
async def get_video(filename: str):
    """Serve a generated video file"""
    try:
        video_path = Path(orchestrator.output_dir) / filename
        
        if not video_path.exists():
            raise HTTPException(status_code=404, detail="Video not found")
        
        return FileResponse(
            path=str(video_path),
            media_type="video/mp4",
            filename=filename
        )
        
    except Exception as e:
        logger.error(f"Error serving video {filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "BellionClips API"}
