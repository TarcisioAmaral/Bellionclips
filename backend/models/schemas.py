from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from enum import Enum


class ClipStatus(str, Enum):
    """Status of a video clip"""
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"


class VideoMetadata(BaseModel):
    """Metadata for a generated clip"""
    title: str
    description: str
    hashtags: str
    transcription: str
    virality_score: Optional[int] = None


class ViralClip(BaseModel):
    """A single viral clip with all its data"""
    id: str
    title: str
    summary: str
    viral_score: int
    duration: str
    duration_seconds: float
    start_time: str
    end_time: str
    status: ClipStatus
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    metadata: Optional[VideoMetadata] = None


class GenerateClipsRequest(BaseModel):
    """Request model for generating clips from a video URL"""
    video_url: HttpUrl


class GenerateClipsResponse(BaseModel):
    """Response model containing generated clips"""
    clips: List[ViralClip]
    total: int
    processing_time: Optional[float] = None


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: Optional[str] = None

# --- Job Models ---

from datetime import datetime
import uuid

class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    DOWNLOADING = "DOWNLOADING"
    DOWNLOADED = "DOWNLOADED"
    TRANSCRIBING = "TRANSCRIBING"
    TRANSCRIBED = "TRANSCRIBED"
    ANALYZING = "ANALYZING"
    ANALYZED = "ANALYZED"
    CUTTING = "CUTTING"
    CUT_READY = "CUT_READY"
    CAPTIONING = "CAPTIONING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class Clip(BaseModel):
    id: str
    filename: str
    url: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    hashtags: Optional[str] = None
    duration_seconds: Optional[float] = None
    viral_score: Optional[int] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    transcript: Optional[List[dict]] = None  # Transcript segments for the clip

class Job(BaseModel):
    id: str
    youtube_url: str
    status: JobStatus
    progress: int = 0
    current_stage: str = "queued"
    clips: List[Clip] = []
    created_at: datetime
    analysis_data: Optional[List[dict]] = None
    error: Optional[str] = None
    # New configuration fields
    clip_duration_min: Optional[int] = None
    clip_duration_max: Optional[int] = None
    caption_style: Optional[str] = "karaoke"
    aspect_ratio: Optional[str] = "9:16"
    # Premium features configuration
    remove_silence: bool = False
    correct_transcript: bool = False

from pydantic import BaseModel, HttpUrl, field_validator
import re

# --- YouTube Info Models ---

class YouTubeInfo(BaseModel):
    """Metadata fetched from a YouTube video URL"""
    title: str
    thumbnail_url: str
    duration: int  # in seconds
    uploader: Optional[str] = None
    view_count: Optional[int] = None
    upload_date: Optional[str] = None

# --- Clip Duration Presets ---

class ClipDurationPreset(BaseModel):
    """Preset for clip duration selection"""
    id: str
    label: str
    min_seconds: int
    max_seconds: int

# Available duration presets
DURATION_PRESETS = [
    ClipDurationPreset(id="auto", label="Auto (0m-3m)", min_seconds=0, max_seconds=180),
    ClipDurationPreset(id="under30", label="<30s", min_seconds=0, max_seconds=30),
    ClipDurationPreset(id="30-59", label="30s~59s", min_seconds=30, max_seconds=59),
    ClipDurationPreset(id="60-89", label="60s~89s", min_seconds=60, max_seconds=89),
    ClipDurationPreset(id="90-180", label="90s~3m", min_seconds=90, max_seconds=180),
    ClipDurationPreset(id="180-300", label="3m~5m", min_seconds=180, max_seconds=300),
    ClipDurationPreset(id="300-600", label="5m~10m", min_seconds=300, max_seconds=600),
    ClipDurationPreset(id="600-900", label="10m~15m", min_seconds=600, max_seconds=900),
]

# --- Caption Style Presets ---

class CaptionStylePreset(BaseModel):
    """Preset for caption styling"""
    id: str
    name: str
    preview_url: Optional[str] = None

# Available caption styles (from projeto_captions + premium)
CAPTION_PRESETS = [
    CaptionStylePreset(id="karaoke", name="Karaokê", preview_url=None),
    CaptionStylePreset(id="premium", name="Premium (CapCut Style)", preview_url=None),
    CaptionStylePreset(id="standard", name="Standard", preview_url=None),
]

# --- Aspect Ratio Options ---

ASPECT_RATIOS = ["9:16", "16:9", "1:1", "4:5"]

# --- Request Models ---

class CreateJobRequest(BaseModel):
    url: str
    clip_duration_min: Optional[int] = None  # seconds
    clip_duration_max: Optional[int] = None  # seconds
    caption_style: Optional[str] = "karaoke"  # karaoke | premium | standard
    aspect_ratio: Optional[str] = "9:16"
    # Premium features
    remove_silence: bool = False
    correct_transcript: bool = False

    @field_validator('url')
    def validate_youtube_url(cls, v):
        # Basic regex for YouTube URLs
        pattern = r'^(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+$'
        if not re.match(pattern, v):
            raise ValueError('Invalid YouTube URL')
        return v
    
    @field_validator('aspect_ratio')
    def validate_aspect_ratio(cls, v):
        if v and v not in ASPECT_RATIOS:
            raise ValueError(f'Invalid aspect ratio. Must be one of: {ASPECT_RATIOS}')
        return v

