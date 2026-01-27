import cv2
import mediapipe as mp
import numpy as np
from moviepy.video.io.VideoFileClip import VideoFileClip

class SmartCropper:
    def __init__(self):
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)

    def detect_face_center(self, frame):
        """
        Returns the relative center (x, y) of the largest face in the frame.
        Returns None if no face found.
        """
        height, width, _ = frame.shape
        results = self.face_detection.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        
        if not results.detections:
            return None

        # Find largest face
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

    def process_video(self, input_path, output_path, start_time, end_time):
        """
        Crops a video segment to 9:16 keeping the face centered.
        """
        print(f"Processing clip: {input_path} ({start_time} - {end_time})")
        clip = VideoFileClip(input_path).subclipped(start_time, end_time)
        
        w, h = clip.size
        target_ratio = 9 / 16
        
        # Calculate target dimensions
        if w / h > target_ratio:
            # Too wide, crop width
            new_w = h * target_ratio
            new_h = h
        else:
            # Too tall (unlikely for horizontal video), crop height
            new_w = w
            new_h = w / target_ratio
            
        # Strict face centering logic
        
        last_center_x = None # Start as None to indicate no face found yet
        
        def crop_filter(frame):
            nonlocal last_center_x
            
            # Detect face in current frame
            center = self.detect_face_center(frame)
            
            if center:
                cx, _ = center
                if last_center_x is None:
                    last_center_x = cx
                elif abs(cx - last_center_x) > 0.05: # Threshold to avoid jitter (5% of screen width)
                    last_center_x = cx
            
            # Use the last known center, or default to 0.5 if no face ever found
            target_x = last_center_x if last_center_x is not None else 0.5
            
            # Calculate crop box based on strict center
            center_x_px = target_x * w
            x1 = int(center_x_px - new_w / 2)
            
            # Clamp to bounds
            if x1 < 0: x1 = 0
            if x1 + new_w > w: x1 = w - new_w
            
            # Crop the frame
            return frame[:, x1:x1+int(new_w)]

        # Apply the filter
        final_clip = clip.image_transform(crop_filter)
        
        # Resize to standard 1080x1920 if needed, or just keep aspect ratio
        # Let's resize to 720x1280 for speed/compatibility
        final_clip = final_clip.resized(height=1280) 
        
        print(f"Writing to {output_path}...")
        final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
        
        return output_path
