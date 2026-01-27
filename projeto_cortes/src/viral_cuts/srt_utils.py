import datetime

def format_timestamp(seconds):
    """
    Formats a float timestamp in seconds to SRT format (HH:MM:SS,mmm).
    """
    td = datetime.timedelta(seconds=seconds)
    # total_seconds() might lose precision for very small microseconds, but good enough for SRT
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    millis = int(round((seconds - total_seconds) * 1000))
    
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

def generate_srt_content(segments, clip_start, clip_end):
    """
    Generates SRT content string for a specific clip time range.
    
    Args:
        segments: List of dicts with 'start', 'end', 'text'.
        clip_start: Start time of the clip in seconds (relative to original video).
        clip_end: End time of the clip in seconds (relative to original video).
        
    Returns:
        String containing the formatted SRT content.
    """
    srt_output = ""
    counter = 1
    
    for seg in segments:
        seg_start = seg['start']
        seg_end = seg['end']
        text = seg['text'].strip()
        
        # Check for overlap
        # We include the segment if it overlaps significantly or is contained within the clip
        # Simple logic: if segment ends before clip starts or starts after clip ends, skip it.
        if seg_end <= clip_start or seg_start >= clip_end:
            continue
            
        # Adjust timestamps relative to clip start
        # Clamp start to 0 if it started before the clip
        rel_start = max(0.0, seg_start - clip_start)
        
        # Clamp end to clip duration if it ends after the clip
        clip_duration = clip_end - clip_start
        rel_end = min(clip_duration, seg_end - clip_start)
        
        # If after clamping, start >= end, it's an invalid segment (e.g. tiny overlap), skip
        if rel_start >= rel_end:
            continue
            
        srt_output += f"{counter}\n"
        srt_output += f"{format_timestamp(rel_start)} --> {format_timestamp(rel_end)}\n"
        srt_output += f"{text}\n\n"
        
        counter += 1
        
    return srt_output
