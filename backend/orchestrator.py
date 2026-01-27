from typing import Dict, Optional
import uuid
import os
import json
from datetime import datetime
from models import Job, JobStatus

class JobManager:
    def __init__(self):
        # In-memory storage for MVP
        self.jobs: Dict[str, Job] = {}

    def create_job(
        self, 
        youtube_url: str,
        clip_duration_min: Optional[int] = None,
        clip_duration_max: Optional[int] = None,
        caption_style: str = "karaoke",
        aspect_ratio: str = "9:16",
        remove_silence: bool = False,
        correct_transcript: bool = False
    ) -> Job:
        """
        Creates a new job for the given YouTube URL with optional configuration.
        """
        job_id = str(uuid.uuid4())
        job = Job(
            id=job_id,
            youtube_url=youtube_url,
            status=JobStatus.QUEUED,
            created_at=datetime.now(),
            clip_duration_min=clip_duration_min,
            clip_duration_max=clip_duration_max,
            caption_style=caption_style,
            aspect_ratio=aspect_ratio,
            remove_silence=remove_silence,
            correct_transcript=correct_transcript
        )
        self.jobs[job_id] = job
        return job

    def get_job(self, job_id: str) -> Optional[Job]:
        """
        Retrieves a job by its ID.
        """
        return self.jobs.get(job_id)

    def update_job_status(self, job_id: str, status: JobStatus, error: Optional[str] = None):
        """
        Updates the status of a job.
        """
        job = self.get_job(job_id)
        if job:
            job.status = status
            if error:
                job.error = error
            # In a real DB, we would save here

from services.youtube import YouTubeDownloader
from services.transcription import TranscriptionService
from services.analysis import AnalysisService
from services.cutting import CuttingService
from services.captioning import CaptioningService
# Premium features
from services.silence_removal import SilenceRemovalService
from services.premium_captioning import PremiumCaptioningService
from services.transcript_correction import TranscriptCorrectionService
import logging

logger = logging.getLogger(__name__)

class JobOrchestrator:
    """
    Coordinates the execution of jobs.
    """
    def __init__(self, job_manager: JobManager):
        self.job_manager = job_manager
        # Output dir relative to backend/
        self.downloader = YouTubeDownloader(output_dir="../videos_output/raw")
        self.transcription_service = TranscriptionService(output_dir="../videos_output/transcripts")
        self.analysis_service = AnalysisService()
        self.cutting_service = CuttingService()
        self.captioning_service = CaptioningService()
        # Premium services
        self.silence_service = SilenceRemovalService(output_dir="../videos_output/silence_removed")
        self.premium_captioning = PremiumCaptioningService(output_dir="../videos_output/final")
        self.transcript_correction = TranscriptCorrectionService()

    async def process_job(self, job_id: str):
        """
        Process a job in the background.
        """
        logger.info(f"Starting processing for job {job_id}")
        
        # 1. Update status to DOWNLOADING
        self.job_manager.update_job_status(job_id, JobStatus.DOWNLOADING)
        
        try:
            job = self.job_manager.get_job(job_id)
            if not job:
                logger.error(f"Job {job_id} not found")
                return

            # 2. Download Video
            logger.info(f"Downloading video for job {job_id}: {job.youtube_url}")
            video_path = self.downloader.download_video(job.youtube_url)
            
            # Update job with file info (if we had a field for it, currently just status)
            # In a real app, we'd store the file path in the job
            
            # 3. Update status to DOWNLOADED
            self.job_manager.update_job_status(job_id, JobStatus.DOWNLOADED)
            logger.info(f"Job {job_id} downloaded successfully to {video_path}")
            
            # 4. Transcribe Video
            logger.info(f"Starting transcription for job {job_id}")
            self.job_manager.update_job_status(job_id, JobStatus.TRANSCRIBING)
            
            transcript_path = self.transcription_service.transcribe_video(video_path, job_id)
            
            if transcript_path:
                self.job_manager.update_job_status(job_id, JobStatus.TRANSCRIBED)
                logger.info(f"Job {job_id} transcribed successfully to {transcript_path}")
            else:
                raise RuntimeError("Transcription returned no result")

            # 5. Analyze Transcript (CrewAI)
            logger.info(f"Starting analysis for job {job_id}")
            self.job_manager.update_job_status(job_id, JobStatus.ANALYZING)
            
            # We need the transcript text. The service saved it to a file.
            # Ideally, TranscriptionService should return the text or we read it back.
            # For now, let's read it back from the file.
            with open(transcript_path, 'r', encoding='utf-8') as f:
                import json
                segments = json.load(f)
            
            # Reconstruct transcript text for the agent (similar to main.py)
            transcript_text = ""
            for seg in segments:
                start = seg['start']
                end = seg['end']
                text = seg['text']
                speaker = seg.get('speaker', 'Unknown')
                transcript_text += f"[{start:.2f} - {end:.2f}] {speaker}: {text}\n"

            analysis_results = self.analysis_service.analyze_transcript(
                transcript_text, 
                job_id,
                # Use None check to preserve 0 as valid value (0 or 30 = 30, which is wrong!)
                clip_duration_min=job.clip_duration_min if job.clip_duration_min is not None else 30,
                clip_duration_max=job.clip_duration_max if job.clip_duration_max is not None else 180,
                aspect_ratio=job.aspect_ratio or "9:16"
            )
            
            # Update job with analysis results
            job = self.job_manager.get_job(job_id)
            if job:
                job.analysis_data = analysis_results
            
            self.job_manager.update_job_status(job_id, JobStatus.ANALYZED)
            logger.info(f"Job {job_id} analyzed successfully. Found {len(analysis_results)} clips.")

            # 6. Cut Video
            logger.info(f"Starting cutting for job {job_id}")
            self.job_manager.update_job_status(job_id, JobStatus.CUTTING)

            # Get video duration for validation
            from moviepy.video.io.VideoFileClip import VideoFileClip
            with VideoFileClip(video_path) as video:
                video_duration = video.duration
            logger.info(f"Video duration: {video_duration:.2f} seconds")

            # Validate and filter analysis_results before cutting
            valid_clips = []
            for i, clip in enumerate(analysis_results):
                start = clip.get('start_time')
                end = clip.get('end_time')
                
                if start is None or end is None:
                    logger.warning(f"Clip {i} missing timestamps, skipping: {clip}")
                    continue
                
                if start >= video_duration:
                    logger.warning(f"Clip {i} start_time ({start:.2f}s) exceeds video duration ({video_duration:.2f}s), skipping")
                    continue
                
                if end > video_duration:
                    logger.warning(f"Clip {i} end_time ({end:.2f}s) exceeds video duration, clamping to {video_duration:.2f}s")
                    clip['end_time'] = video_duration
                    end = video_duration
                
                if start >= end:
                    logger.warning(f"Clip {i} invalid range: start_time ({start:.2f}s) >= end_time ({end:.2f}s), skipping")
                    continue
                
                logger.info(f"Valid clip {i}: {start:.2f}s - {end:.2f}s (duration: {end-start:.2f}s)")
                valid_clips.append(clip)
            
            if not valid_clips:
                raise RuntimeError("No valid clips found after timestamp validation")
            
            analysis_results = valid_clips  # Replace with validated list
            logger.info(f"Validated {len(valid_clips)} clips for cutting")
            
            # Determine layout (can be passed in Job config or detected)
            # Defaulting to 'auto' or 'split' if we detect wide source
            clip_layout = "auto"
            if job.aspect_ratio == "9:16":
                # If we had metadata about source being a screenshare, we'd use 'split'
                # For now, let's allow a heuristic or just use the improved static crop
                pass

            clip_paths = self.cutting_service.cut_video(
                video_path, 
                analysis_results, 
                job_id,
                aspect_ratio=job.aspect_ratio or "9:16",
                layout=clip_layout
            )
            
            self.job_manager.update_job_status(job_id, JobStatus.CUT_READY)
            logger.info(f"Job {job_id} cutting complete. Created {len(clip_paths)} clips.")

            # 7. Captioning
            logger.info(f"Starting captioning for job {job_id}")
            self.job_manager.update_job_status(job_id, JobStatus.CAPTIONING)

            # Configurar CaptioningService com aspect ratio correto para fontes responsivas
            current_aspect_ratio = job.aspect_ratio or "9:16"
            self.captioning_service.set_aspect_ratio(current_aspect_ratio)
            logger.info(f"CaptioningService configured for aspect ratio: {current_aspect_ratio}")

            captioned_clip_paths = []
            clip_transcripts = []  # Store transcripts for each clip
            
            # Iterate over clips and analysis results to match transcript
            # Assumption: clip_paths are in same order as analysis_results
            for clip_path, clip_info in zip(clip_paths, analysis_results):
                clip_start = clip_info.get('start_time', 0.0)
                clip_end = clip_info.get('end_time', 0.0)
                
                # Filter and adjust transcript for this clip
                clip_transcript = []
                for seg in segments:
                    # Check if segment overlaps with clip
                    # Simple check: if segment start is within clip range
                    # Better: check overlap
                    seg_start = seg['start']
                    seg_end = seg['end']
                    
                    if seg_end > clip_start and seg_start < clip_end:
                        # Segment overlaps
                        # Adjust timestamps relative to clip start
                        adjusted_seg = seg.copy()
                        adjusted_seg['start'] = max(0.0, seg_start - clip_start)
                        adjusted_seg['end'] = min(clip_end - clip_start, seg_end - clip_start)
                        
                        # Also adjust words if present
                        if 'words' in seg:
                            adjusted_words = []
                            for word in seg['words']:
                                w_start = word['start']
                                w_end = word['end']
                                if w_end > clip_start and w_start < clip_end:
                                    adj_w = word.copy()
                                    adj_w['start'] = max(0.0, w_start - clip_start)
                                    adj_w['end'] = min(clip_end - clip_start, w_end - clip_start)
                                    adjusted_words.append(adj_w)
                            adjusted_seg['words'] = adjusted_words
                        
                        clip_transcript.append(adjusted_seg)
                
                # Store transcript for this clip
                clip_transcripts.append(clip_transcript)
                clip_info['clip_transcript'] = clip_transcript
                
                # --- PREMIUM FEATURE: Transcript Correction ---
                if job.correct_transcript and self.transcript_correction.is_available():
                    logger.info(f"Correcting transcript for clip {clip_path}")
                    corrected_transcript = self.transcript_correction.correct_segments(clip_transcript)
                    clip_transcript = corrected_transcript
                    clip_info['clip_transcript'] = corrected_transcript
                
                # --- PREMIUM FEATURE: Silence Removal ---
                if job.remove_silence:
                    logger.info(f"Removing silence from clip {clip_path}")
                    clip_path, adjusted_transcript = self.silence_service.remove_silence_inplace(clip_path, clip_transcript)
                    if adjusted_transcript:
                        clip_transcript = adjusted_transcript
                        clip_info['clip_transcript'] = adjusted_transcript
                
                # Apply captions based on style
                if job.caption_style == "premium":
                    logger.info(f"Applying PREMIUM captions (CapCut style) to {clip_path}")
                    captioned_path = self.premium_captioning.add_captions(clip_path, clip_transcript, job_id)
                elif job.caption_style == "standard":
                    logger.info(f"Skipping captions (standard mode) for {clip_path}")
                    captioned_path = clip_path  # No captions
                else:  # karaoke (default)
                    captioned_path = self.captioning_service.add_captions(clip_path, clip_transcript, job_id)
                captioned_clip_paths.append(captioned_path)

                # --- Story 4.2: Metadata Generation ---
                try:
                    # Reconstruct text for SeoCrew
                    clip_text = ""
                    for seg in clip_transcript:
                        clip_text += f"{seg.get('text', '')} "
                    
                    # Generate Metadata
                    metadata = self.analysis_service.generate_metadata(clip_text.strip(), job_id)
                    
                    # Save metadata.json
                    # Assuming captioned_path is in videos_output/final/
                    base_name = os.path.splitext(os.path.basename(captioned_path))[0]
                    metadata_filename = f"{base_name}.json"
                    metadata_path = os.path.join(os.path.dirname(captioned_path), metadata_filename)
                    
                    with open(metadata_path, 'w', encoding='utf-8') as f:
                        json.dump(metadata, f, indent=2, ensure_ascii=False)
                        
                    logger.info(f"Saved metadata to {metadata_path}")
                    
                    # Store metadata for Clip object creation
                    # We attach it to the clip_info temporarily or use a parallel list
                    clip_info['metadata'] = metadata
                    
                except Exception as e:
                    logger.error(f"Failed to generate/save metadata for clip {clip_path}: {e}")
                    clip_info['metadata'] = {}
                # --------------------------------------

            # Update job with created clips (using captioned paths)
            from models import Clip
            
            job = self.job_manager.get_job(job_id)
            if job:
                new_clips = []  # Fixed: removed duplicate line
                for path, info in zip(captioned_clip_paths, analysis_results):
                    filename = os.path.basename(path)
                    clip_id = str(uuid.uuid4())
                    meta = info.get('metadata', {})
                    clip_transcript = info.get('clip_transcript', [])
                    start_time = info.get('start_time', 0.0)
                    end_time = info.get('end_time', 0.0)
                    duration = end_time - start_time
                    
                    # Transform transcript for frontend (add id field)
                    frontend_transcript = []
                    for i, seg in enumerate(clip_transcript):
                        frontend_transcript.append({
                            'id': str(i),
                            'start': seg.get('start', 0),
                            'end': seg.get('end', 0),
                            'text': seg.get('text', '')
                        })
                    
                    new_clips.append(Clip(
                        id=clip_id, 
                        filename=filename,
                        title=meta.get('title'),
                        description=meta.get('description'),
                        hashtags=meta.get('hashtags'),
                        start_time=start_time,
                        end_time=end_time,
                        duration_seconds=duration,
                        viral_score=info.get('virality_score', 85),
                        transcript=frontend_transcript
                    ))
                    
                    # Save full clip data for debugging/persistence
                    try:
                        full_json_path = path.replace('.mp4', '.full.json')
                        with open(full_json_path, 'w', encoding='utf-8') as f:
                            json.dump(new_clips[-1].model_dump(), f, indent=2, ensure_ascii=False)
                        logger.info(f"Saved full clip data to {full_json_path}")
                    except Exception as e:
                        logger.error(f"Failed to save full clip data: {e}")
                job.clips = new_clips
                
                # Debug logging for each clip
                for clip in new_clips:
                    logger.info(f"Clip created: id={clip.id}, filename={clip.filename}, duration={clip.duration_seconds:.1f}s, transcript_segments={len(clip.transcript) if clip.transcript else 0}")

            self.job_manager.update_job_status(job_id, JobStatus.COMPLETED)
            logger.info(f"Job {job_id} completed successfully. Created {len(captioned_clip_paths)} captioned clips.")
            
        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            self.job_manager.update_job_status(job_id, JobStatus.FAILED, str(e))
