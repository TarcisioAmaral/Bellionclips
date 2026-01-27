import os
import logging
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import cv2
import mediapipe as mp
import numpy as np
from moviepy.video.io.VideoFileClip import VideoFileClip
from moviepy.video.fx.all import crop, resize

logger = logging.getLogger(__name__)

# Mapeamento de aspect ratios para resoluções de saída
ASPECT_RATIO_RESOLUTIONS = {
    "9:16": (1080, 1920),  # TikTok/Shorts (vertical)
    "16:9": (1920, 1080),  # YouTube (landscape)
    "1:1": (1080, 1080),   # Instagram Square
    "4:5": (1080, 1350),   # Instagram Portrait
}

# Buffers de segurança para evitar cortes abruptos
# IMPORTANTE: Se estes valores forem alterados, o orchestrator deve ajustar a legenda
CLIP_END_BUFFER_SECONDS = 1.0    # Reduzido para ser mais preciso
CLIP_START_BUFFER_SECONDS = 0.0  # Removido por padrão para sincronia perfeita

class CuttingService:
    def __init__(self):
        """
        Initialize the CuttingService with face detection.
        """
        self.output_dir = Path("videos_output/clips")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize MediaPipe Face Detection
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=1,  # 0 for short-range, 1 for full-range
            min_detection_confidence=0.5
        )
        logger.info("CuttingService initialized with MediaPipe face detection")

    def detect_face_center(self, frame: np.ndarray) -> Optional[Tuple[float, float]]:
        """
        Detect the center of the largest face in the frame.
        
        Args:
            frame: BGR image array from video frame
            
        Returns:
            Tuple of (center_x, center_y) in relative coordinates (0-1),
            or None if no face detected.
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(rgb_frame)
        
        if not results.detections:
            return None

        # Find largest face by bounding box area
        largest_face = None
        max_area = 0

        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            area = bbox.width * bbox.height
            if area > max_area:
                max_area = area
                largest_face = bbox

        if largest_face:
            center_x = largest_face.xmin + largest_face.width / 2
            center_y = largest_face.ymin + largest_face.height / 2
            return (center_x, center_y)
        
        return None

    def get_face_position_from_clip(self, video_path: str, start_time: float, end_time: float) -> float:
        """
        Sample the clip to find average face position.
        Samples 5 frames (more robust than 3).
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        duration = end_time - start_time
        
        # Sample 5 frames across the clip
        sample_times = [
            start_time + duration * 0.1,
            start_time + duration * 0.3,
            start_time + duration * 0.5,
            start_time + duration * 0.7,
            start_time + duration * 0.9
        ]
        
        face_positions = []
        for t in sample_times:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ret, frame = cap.read()
            if ret:
                center = self.detect_face_center(frame)
                if center:
                    face_positions.append(center[0])
        
        cap.release()
        
        if face_positions:
            # Simple average
            avg_x = sum(face_positions) / len(face_positions)
            logger.info(f"Face detected at average X: {avg_x:.2f} (from {len(face_positions)} samples)")
            return avg_x
        return 0.5

    def cut_video(
        self, 
        video_path: str, 
        ranges: List[Dict[str, Any]], 
        job_id: str, 
        aspect_ratio: str = "9:16",
        layout: str = "auto"
    ) -> List[str]:
        """
        Cut the video into segments with STATIC face-centered cropping.
        Face is detected once per clip and crop position remains fixed.
        
        Args:
            video_path: Path to the source video file.
            ranges: List of dictionaries with 'start_time' and 'end_time'.
            job_id: The ID of the job (for naming).
            aspect_ratio: Target aspect ratio for clips (9:16, 16:9, 1:1, 4:5).
            
        Returns:
            List of paths to the created clip files.
        """
        logger.info(f"Starting video cutting for job {job_id} with {len(ranges)} segments. Aspect ratio: {aspect_ratio}")
        logger.info(f"Using STATIC face-centered cropping (single detection per clip)")
        created_files = []
        
        # Get target resolution
        target_w, target_h = ASPECT_RATIO_RESOLUTIONS.get(aspect_ratio, (1080, 1920))
        target_ratio = target_w / target_h
        logger.info(f"Target resolution: {target_w}x{target_h} (ratio: {target_ratio:.4f})")

        try:
            with VideoFileClip(video_path) as video:
                video_duration = video.duration
                w, h = video.size
                logger.info(f"Source video: {w}x{h}, duration: {video_duration:.2f}s")
                
                # Calculate crop dimensions (same for all clips)
                if w / h > target_ratio:
                    # Too wide, crop width
                    new_w = int(h * target_ratio)
                    new_h = int(h)
                else:
                    # Too tall, crop height
                    new_w = int(w)
                    new_h = int(w / target_ratio)

                # H.264 requires even dimensions
                new_w = new_w - (new_w % 2)
                new_h = new_h - (new_h % 2)
                
                logger.info(f"Crop dimensions: {new_w}x{new_h}")
                
                for i, segment in enumerate(ranges):
                    start = segment.get('start_time')
                    end = segment.get('end_time')
                    
                    if start is None or end is None:
                        logger.warning(f"Skipping segment {i}: missing start/end time")
                        continue
                    
                    # Aplicar buffers de segurança para evitar cortes abruptos
                    original_start, original_end = start, end
                    start = max(0, start - CLIP_START_BUFFER_SECONDS)  # Buffer no início
                    end = end + CLIP_END_BUFFER_SECONDS  # Buffer no final para não cortar palavras
                    
                    logger.info(f"Segment {i}: original [{original_start:.2f}s - {original_end:.2f}s] -> buffered [{start:.2f}s - {end:.2f}s]")
                    
                    # Validate timestamps
                    if start >= video_duration:
                        logger.warning(f"Skipping segment {i}: start ({start:.2f}s) >= duration ({video_duration:.2f}s)")
                        continue
                    
                    if end > video_duration:
                        logger.warning(f"Segment {i}: clamping end to {video_duration:.2f}s")
                        end = video_duration
                    
                    if start >= end:
                        logger.warning(f"Skipping segment {i}: start >= end")
                        continue
                        
                    logger.info(f"Processing segment {i}: {start:.2f}s - {end:.2f}s (with safety buffers)")
                    
                    # 1. Detect face position ONCE for this clip (static)
                    face_x = self.get_face_position_from_clip(video_path, start, end)
                    
                    # 2. Calculate STATIC crop position based on face
                    center_x_px = int(face_x * w)
                    x1 = center_x_px - new_w // 2
                    
                    # Clamp to bounds
                    x1 = max(0, min(x1, w - new_w))
                    
                    # Y position: keep top of frame (faces are in upper portion)
                    y1 = 0
                    
                    logger.info(f"Static crop position: x1={x1}, y1={y1}, w={new_w}, h={new_h}")
                    
                    # 3. Extract subclip
                    clip = video.subclip(start, end)
                    
                    # 4. Apply Layout & Crop
                    if layout == "split":
                        # Specialized "Split" layout: Top 70% is Content, Bottom 30% is Persona (Webcam)
                        # This usually requires specific logic to find webcam. 
                        # For now, we'll do a simple "Zoom on Persona" centered crop but with 
                        # better context, or a stack if we had multiple inputs.
                        # Since we only have one input, we'll assume the persona is at face_x.
                        logger.info("Applying SPLIT layout (experimental zoom)")
                        clip = crop(clip, x1=x1, y1=0, width=new_w, height=new_h)
                    elif layout == "persona":
                        # Tighter crop on the face
                        persona_w = int(new_w * 0.8)
                        persona_h = int(new_h * 0.8)
                        px1 = max(0, min(center_x_px - persona_w // 2, w - persona_w))
                        clip = crop(clip, x1=px1, y1=0, width=persona_w, height=persona_h)
                    else:
                        # Standard center face crop
                        clip = crop(clip, x1=x1, y1=y1, width=new_w, height=new_h)
                    
                    # 5. Resize to target resolution
                    clip = resize(clip, newsize=(target_w, target_h))

                    # 6. Save file
                    output_filename = f"job_{job_id}_clip_{i+1}.mp4"
                    output_path = self.output_dir / output_filename
                    
                    logger.info(f"Writing clip to {output_path}")
                    clip.write_videofile(
                        str(output_path), 
                        codec="libx264", 
                        audio_codec="aac", 
                        ffmpeg_params=["-pix_fmt", "yuv420p"],
                        logger=None
                    )
                    
                    created_files.append(str(output_path))
                    
        except Exception as e:
            logger.error(f"Error during video cutting for job {job_id}: {e}")
            raise

        logger.info(f"Completed cutting for job {job_id}. Created {len(created_files)} clips with static face-centered cropping.")
        return created_files
