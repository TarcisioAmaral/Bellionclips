"""
YouTube Info Routes
Fetches metadata from YouTube videos without downloading.
"""
from fastapi import APIRouter, HTTPException, Query
import logging
import yt_dlp
import httpx
import re

from models import YouTubeInfo

router = APIRouter(prefix="/api/youtube", tags=["youtube"])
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


async def get_info_via_oembed(video_id: str) -> dict:
    """Get video info using YouTube oEmbed API (no auth required)"""
    oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(oembed_url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {
                'title': data.get('title', 'Unknown Title'),
                'thumbnail_url': f"https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg",
                'uploader': data.get('author_name'),
                'duration': None,  # oEmbed doesn't provide duration
            }
    return None


def get_info_via_ytdlp(url: str) -> dict:
    """Try to get info via yt-dlp with various fallback clients"""
    # Try different clients in order of reliability
    clients_to_try = [
        ['ios'],
        ['android'],
        ['web'],
        ['mweb'],
    ]
    
    for clients in clients_to_try:
        try:
            ydl_opts = {
                'quiet': True,
                'skip_download': True,
                'no_warnings': True,
                'extract_flat': False,
                'extractor_args': {'youtube': {'player_client': clients}},
                'socket_timeout': 10,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if info:
                    return info
        except Exception as e:
            logger.warning(f"yt-dlp with {clients} failed: {e}")
            continue
    
    return None


@router.get("/info", response_model=YouTubeInfo)
async def get_youtube_info(url: str = Query(..., description="YouTube video URL")):
    """
    Fetch metadata from a YouTube video URL without downloading.
    Uses oEmbed API as primary method, yt-dlp as fallback.
    """
    logger.info(f"Fetching YouTube info for: {url}")
    
    # Extract video ID
    video_id = extract_video_id(url)
    if not video_id:
        raise HTTPException(status_code=400, detail="Invalid YouTube URL")
    
    # Try oEmbed first (most reliable, no auth needed)
    try:
        oembed_data = await get_info_via_oembed(video_id)
        if oembed_data:
            logger.info(f"Got info via oEmbed: {oembed_data['title']}")
            
            # Try to get duration via yt-dlp (optional)
            duration = 0
            try:
                ytdlp_info = get_info_via_ytdlp(url)
                if ytdlp_info:
                    duration = ytdlp_info.get('duration', 0)
            except:
                pass
            
            return YouTubeInfo(
                title=oembed_data['title'],
                thumbnail_url=oembed_data['thumbnail_url'],
                duration=duration,
                uploader=oembed_data.get('uploader'),
                view_count=None,
                upload_date=None
            )
    except Exception as e:
        logger.warning(f"oEmbed failed: {e}")
    
    # Fallback to yt-dlp
    try:
        info = get_info_via_ytdlp(url)
        if info:
            # Extract thumbnail
            thumbnails = info.get('thumbnails', [])
            thumbnail_url = f"https://i.ytimg.com/vi/{video_id}/maxresdefault.jpg"
            if thumbnails:
                thumbnail_url = thumbnails[-1].get('url', thumbnail_url)
            
            return YouTubeInfo(
                title=info.get('title', 'Unknown Title'),
                thumbnail_url=thumbnail_url,
                duration=info.get('duration', 0),
                uploader=info.get('uploader'),
                view_count=info.get('view_count'),
                upload_date=info.get('upload_date')
            )
    except Exception as e:
        logger.error(f"yt-dlp fallback failed: {e}")
    
    raise HTTPException(status_code=400, detail="Could not fetch video info. YouTube may be blocking requests.")


@router.get("/presets/durations")
async def get_duration_presets():
    """Get available clip duration presets"""
    from models import DURATION_PRESETS
    return {"presets": [p.model_dump() for p in DURATION_PRESETS]}

@router.get("/presets/captions")
async def get_caption_presets():
    """Get available caption style presets"""
    from models import CAPTION_PRESETS
    return {"presets": [p.model_dump() for p in CAPTION_PRESETS]}

@router.get("/presets/aspect-ratios")
async def get_aspect_ratios():
    """Get available aspect ratio options"""
    from models import ASPECT_RATIOS
    return {"ratios": ASPECT_RATIOS}
