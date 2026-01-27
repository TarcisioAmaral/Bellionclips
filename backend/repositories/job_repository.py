"""
Job Repository for Database Operations

Provides async database operations for Job and Clip entities.
Converts between SQLAlchemy models and Pydantic schemas for API compatibility.
"""

import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.db_models import Job as JobDB, Clip as ClipDB, User as UserDB
from models.schemas import Job, Clip, JobStatus


class JobRepository:
    """
    Repository for Job database operations.
    Provides async CRUD operations with Pydantic model conversion.
    """
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_job(
        self,
        youtube_url: str,
        clip_duration_min: Optional[int] = None,
        clip_duration_max: Optional[int] = None,
        caption_style: str = "karaoke",
        aspect_ratio: str = "9:16",
        user_id: Optional[uuid.UUID] = None
    ) -> Job:
        """
        Create a new job in the database.
        Returns a Pydantic Job model for API compatibility.
        """
        job_id = uuid.uuid4()
        
        db_job = JobDB(
            id=job_id,
            user_id=user_id,
            youtube_url=youtube_url,
            status=JobStatus.QUEUED.value,
            progress=0,
            current_stage="queued",
            clip_duration_min=clip_duration_min,
            clip_duration_max=clip_duration_max,
            caption_style=caption_style,
            aspect_ratio=aspect_ratio,
            created_at=datetime.utcnow()
        )
        
        self.session.add(db_job)
        await self.session.commit()
        await self.session.refresh(db_job)
        
        return self._to_pydantic(db_job)
    
    async def get_job(self, job_id: str) -> Optional[Job]:
        """
        Get a job by ID with its clips.
        Returns None if not found.
        """
        try:
            job_uuid = uuid.UUID(job_id)
        except ValueError:
            return None
            
        result = await self.session.execute(
            select(JobDB)
            .options(selectinload(JobDB.clips))
            .where(JobDB.id == job_uuid)
        )
        db_job = result.scalar_one_or_none()
        
        if db_job is None:
            return None
            
        return self._to_pydantic(db_job)
    
    async def update_job_status(
        self, 
        job_id: str, 
        status: JobStatus, 
        error: Optional[str] = None,
        progress: Optional[int] = None,
        current_stage: Optional[str] = None
    ) -> Optional[Job]:
        """
        Update job status and optionally error, progress, and stage.
        """
        try:
            job_uuid = uuid.UUID(job_id)
        except ValueError:
            return None
        
        update_data = {"status": status.value}
        
        if error is not None:
            update_data["error"] = error
        if progress is not None:
            update_data["progress"] = progress
        if current_stage is not None:
            update_data["current_stage"] = current_stage
        if status == JobStatus.COMPLETED:
            update_data["completed_at"] = datetime.utcnow()
            
        await self.session.execute(
            update(JobDB)
            .where(JobDB.id == job_uuid)
            .values(**update_data)
        )
        await self.session.commit()
        
        return await self.get_job(job_id)
    
    async def add_clip(
        self,
        job_id: str,
        filename: str,
        url: Optional[str] = None,
        title: Optional[str] = None,
        description: Optional[str] = None,
        hashtags: Optional[str] = None,
        duration_seconds: Optional[float] = None,
        viral_score: Optional[int] = None,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        transcript: Optional[List[dict]] = None
    ) -> Optional[Clip]:
        """
        Add a clip to a job.
        """
        try:
            job_uuid = uuid.UUID(job_id)
        except ValueError:
            return None
            
        clip_id = uuid.uuid4()
        
        db_clip = ClipDB(
            id=clip_id,
            job_id=job_uuid,
            filename=filename,
            url=url,
            title=title,
            description=description,
            hashtags=hashtags,
            duration_seconds=duration_seconds,
            viral_score=viral_score,
            start_time=start_time,
            end_time=end_time,
            transcript=transcript,
            created_at=datetime.utcnow()
        )
        
        self.session.add(db_clip)
        await self.session.commit()
        await self.session.refresh(db_clip)
        
        return self._clip_to_pydantic(db_clip)
    
    async def update_job_analysis_data(self, job_id: str, analysis_data: List[dict]) -> Optional[Job]:
        """
        Update job analysis data (JSONB field).
        """
        try:
            job_uuid = uuid.UUID(job_id)
        except ValueError:
            return None
            
        await self.session.execute(
            update(JobDB)
            .where(JobDB.id == job_uuid)
            .values(analysis_data=analysis_data)
        )
        await self.session.commit()
        
        return await self.get_job(job_id)
    
    def _to_pydantic(self, db_job: JobDB) -> Job:
        """
        Convert SQLAlchemy Job to Pydantic Job model.
        """
        clips = [self._clip_to_pydantic(c) for c in db_job.clips] if db_job.clips else []
        
        return Job(
            id=str(db_job.id),
            youtube_url=db_job.youtube_url,
            status=JobStatus(db_job.status),
            progress=db_job.progress,
            current_stage=db_job.current_stage,
            clips=clips,
            created_at=db_job.created_at,
            analysis_data=db_job.analysis_data,
            error=db_job.error,
            clip_duration_min=db_job.clip_duration_min,
            clip_duration_max=db_job.clip_duration_max,
            caption_style=db_job.caption_style,
            aspect_ratio=db_job.aspect_ratio
        )
    
    def _clip_to_pydantic(self, db_clip: ClipDB) -> Clip:
        """
        Convert SQLAlchemy Clip to Pydantic Clip model.
        """
        return Clip(
            id=str(db_clip.id),
            filename=db_clip.filename,
            url=db_clip.url,
            title=db_clip.title,
            description=db_clip.description,
            hashtags=db_clip.hashtags,
            duration_seconds=db_clip.duration_seconds,
            viral_score=db_clip.viral_score,
            start_time=db_clip.start_time,
            end_time=db_clip.end_time,
            transcript=db_clip.transcript
        )
