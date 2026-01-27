import os
import sys
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

# Add project root to path to allow importing from projeto_cortes
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

try:
    from projeto_cortes.src.viral_cuts.crew import ViralCutsCrew, SeoCrew
except ImportError:
    logging.error("Could not import ViralCutsCrew or SeoCrew from projeto_cortes. Check python path.")
    ViralCutsCrew = None
    SeoCrew = None

logger = logging.getLogger(__name__)

class AnalysisService:
    def __init__(self):
        """
        Initialize the AnalysisService.
        """
        if ViralCutsCrew:
            try:
                self.crew = ViralCutsCrew()
                logger.info("ViralCutsCrew initialized successfully.")
            except Exception as e:
                logger.error(f"Failed to initialize ViralCutsCrew: {e}")
                self.crew = None
        else:
            self.crew = None
            logger.warning("ViralCutsCrew not available due to import error.")

        if SeoCrew:
            try:
                self.seo_crew = SeoCrew()
                logger.info("SeoCrew initialized successfully.")
            except Exception as e:
                logger.error(f"Failed to initialize SeoCrew: {e}")
                self.seo_crew = None
        else:
            self.seo_crew = None
            logger.warning("SeoCrew not available due to import error.")

    def analyze_transcript(
        self, 
        transcript_text: str, 
        job_id: str,
        clip_duration_min: int = 30,
        clip_duration_max: int = 180,
        aspect_ratio: str = "9:16"
    ) -> List[Dict[str, Any]]:
        """
        Analyze the transcript using CrewAI to identify viral clips.

        Args:
            transcript_text: The full text of the transcript.
            job_id: The ID of the job (for logging).
            clip_duration_min: Minimum clip duration in seconds (default 30).
            clip_duration_max: Maximum clip duration in seconds (default 180).
            aspect_ratio: Target aspect ratio for clips (e.g., "9:16").

        Returns:
            A list of dictionaries representing the selected clips.
            Each clip should have 'start_time', 'end_time', 'title', 'reasoning', 'virality_score'.
        """
        if not self.crew:
            logger.error("AnalysisService not initialized correctly.")
            raise RuntimeError("AnalysisService not available.")

        logger.info(f"Starting analysis for job {job_id}...")
        logger.info(f"Duration constraints: {clip_duration_min}s - {clip_duration_max}s, Aspect ratio: {aspect_ratio}")

        try:
            # Build inputs for the crew
            inputs = {
                'transcript': transcript_text,
                'clip_duration_min': clip_duration_min,
                'clip_duration_max': clip_duration_max,
                'aspect_ratio': aspect_ratio
            }
            
            # Kickoff the crew
            # Note: kickoff might be blocking. In a real async app, we might want to run this in a thread.
            # For now, we assume it's running in a background task or threadpool from the orchestrator.
            # Kickoff the crew
            try:
                result = self.crew.crew().kickoff(inputs=inputs)
                raw_output = str(result)
            except Exception as e:
                logger.error(f"CrewAI kickoff failed with error type {type(e)}: {e}")
                
                # Check if we can recover output from exception or file
                # Some CrewAI errors have 'output' attribute
                if hasattr(e, 'output') and e.output:
                    logger.info("Recovering output from exception attribute")
                    raw_output = str(e.output)
                
                # Check if output file exists (defined in crew.py)
                elif os.path.exists('viral_clips.json'):
                    logger.info("Recovering output from viral_clips.json file")
                    with open('viral_clips.json', 'r', encoding='utf-8') as f:
                        raw_output = f.read()
                else:
                    logger.error("Could not recover any output from failed crew execution")
                    raise e
            
            logger.debug(f"Raw CrewAI output for job {job_id}: {raw_output}")

            # Parse the result
            clips = self._parse_crew_output(raw_output)
            
            # Post-process: filter clips by duration if needed
            # Only filter if there are actual constraints (not the default "Auto" which is 0-180)
            should_filter = (clip_duration_min > 0) or (clip_duration_max < 900)
            logger.info(f"Post-filter: min={clip_duration_min}, max={clip_duration_max}, should_filter={should_filter}")
            
            if should_filter:
                filtered_clips = []
                for clip in clips:
                    duration = clip.get('end_time', 0) - clip.get('start_time', 0)
                    # If min is 0, only check max constraint
                    if clip_duration_min == 0:
                        if duration <= clip_duration_max:
                            filtered_clips.append(clip)
                        else:
                            logger.info(f"Filtering out clip (duration {duration:.1f}s exceeds max {clip_duration_max}s)")
                    elif clip_duration_min <= duration <= clip_duration_max:
                        filtered_clips.append(clip)
                    else:
                        logger.info(f"Filtering out clip (duration {duration:.1f}s not in range {clip_duration_min}-{clip_duration_max}s)")
                clips = filtered_clips
            
            logger.info(f"Analysis complete for job {job_id}. Found {len(clips)} clips.")
            return clips

        except Exception as e:
            logger.error(f"Analysis failed for job {job_id}: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            raise

    def _parse_crew_output(self, raw_output: str) -> List[Dict[str, Any]]:
        """
        Parse the raw string output from CrewAI into a structured list of clips.
        Uses multiple aggressive strategies to extract JSON from any format.
        """
        import re
        
        logger.info(f"Parsing crew output (length: {len(raw_output)} chars)")
        logger.debug(f"Raw crew output (first 500 chars): {str(raw_output)[:500]}")
        
        cleaned_result = raw_output.strip()
        
        # Strategy 1: Remove markdown code blocks
        if cleaned_result.startswith("```json"):
            cleaned_result = cleaned_result[7:]
            if cleaned_result.endswith("```"):
                cleaned_result = cleaned_result[:-3]
        elif cleaned_result.startswith("```"):
            cleaned_result = cleaned_result[3:]
            if cleaned_result.endswith("```"):
                cleaned_result = cleaned_result[:-3]
        
        cleaned_result = cleaned_result.strip()
        
        # Strategy 2: Use regex to find JSON array
        # Look for pattern: [ ... ] with proper nesting
        array_pattern = r'\[(?:[^\[\]]|\[(?:[^\[\]]|\[[^\[\]]*\])*\])*\]'
        array_matches = re.findall(array_pattern, cleaned_result, re.DOTALL)
        
        if array_matches:
            # Try the longest match first (most likely to be complete)
            array_matches.sort(key=len, reverse=True)
            for match in array_matches:
                try:
                    data = json.loads(match)
                    if isinstance(data, list) and len(data) > 0:
                        logger.info(f"✓ Successfully extracted {len(data)} clips using regex")
                        return data
                except json.JSONDecodeError:
                    continue
        
        # Strategy 3: Find first [ and last ]
        first_bracket = cleaned_result.find('[')
        last_bracket = cleaned_result.rfind(']')
        
        if first_bracket >= 0 and last_bracket > first_bracket:
            extracted = cleaned_result[first_bracket:last_bracket+1]
            logger.debug(f"Extracted by brackets (first 500 chars): {extracted[:500]}")
            try:
                data = json.loads(extracted)
                if isinstance(data, list):
                    logger.info(f"✓ Successfully parsed {len(data)} clips using bracket extraction")
                    return data
            except json.JSONDecodeError as e:
                logger.warning(f"Bracket extraction failed: {e.msg}")
        
        # Strategy 4: Try to parse as-is
        try:
            data = json.loads(cleaned_result)
            
            if isinstance(data, list):
                logger.info(f"✓ Successfully parsed {len(data)} clips from direct parse")
                return data
            elif isinstance(data, dict):
                if 'viral_clips' in data:
                    logger.info(f"✓ Successfully parsed {len(data['viral_clips'])} clips from 'viral_clips' key")
                    return data['viral_clips']
                elif 'clips' in data:
                    logger.info(f"✓ Successfully parsed {len(data['clips'])} clips from 'clips' key")
                    return data['clips']
            
            logger.warning(f"Unexpected JSON structure: {data.keys() if isinstance(data, dict) else type(data)}")
            logger.debug(f"Full parsed data: {data}")
            return []

        except json.JSONDecodeError as e:
            logger.error(f"✗ All JSON parsing strategies failed!")
            logger.error(f"JSON error at line {e.lineno}, column {e.colno}: {e.msg}")
            logger.error(f"Full cleaned output:\n{cleaned_result}")
            logger.error(f"Full raw output:\n{raw_output}")
            
            # Last resort: Try to extract individual clip objects
            logger.info("Attempting last-resort individual object extraction...")
            clip_pattern = r'\{[^{}]*"title"[^{}]*\}'
            clip_matches = re.findall(clip_pattern, cleaned_result, re.DOTALL)
            
            if clip_matches:
                clips = []
                for match in clip_matches:
                    try:
                        clip = json.loads(match)
                        clips.append(clip)
                    except:
                        continue
                
                if clips:
                    logger.info(f"✓ Extracted {len(clips)} clips using individual object extraction")
                    return clips
            
            raise ValueError(f"Unable to parse JSON from CrewAI output. Error: {e.msg}. Check logs for full output.")

    def generate_metadata(self, clip_transcript: str, job_id: str) -> Dict[str, Any]:
        """
        Generate metadata (Title, Description, Hashtags) for a clip using SeoCrew.
        """
        if not self.seo_crew:
            logger.warning("SeoCrew not initialized. Returning empty metadata.")
            return {}

        logger.info(f"Generating metadata for clip in job {job_id}...")
        try:
            inputs = {'clip_transcript': clip_transcript}
            # Kickoff the crew
            result = self.seo_crew.crew().kickoff(inputs=inputs)
            
            logger.debug(f"Raw SeoCrew output for job {job_id}: {result}")

            # Parse the result
            metadata = self._parse_seo_output(str(result))
            
            logger.info(f"Metadata generation complete for job {job_id}.")
            return metadata

        except Exception as e:
            logger.error(f"Metadata generation failed for job {job_id}: {e}")
            return {}

    def _parse_seo_output(self, raw_output: str) -> Dict[str, Any]:
        """
        Parse the raw text output from SeoCrew into a structured dictionary.
        Expected format contains:
        1. TÍTULO: ...
        2. DESCRIÇÃO: ...
        3. HASHTAGS: ...
        """
        import re
        
        metadata = {
            "title": "",
            "description": "",
            "hashtags": ""
        }
        
        # Normalize newlines
        text = raw_output.replace('\r\n', '\n')
        
        # Remove markdown asterisks from titles (e.g., **Title** -> Title)
        def clean_markdown(s: str) -> str:
            if not s:
                return ""
            # Remove bold asterisks
            s = re.sub(r'\*\*([^*]+)\*\*', r'\1', s)
            # Remove single asterisks
            s = s.replace('*', '')
            return s.strip()
        
        # Regex patterns to capture content between markers
        # We use DOTALL (re.S) to capture multi-line content
        
        # Capture Title (start to Description or Hashtags)
        # Look for Title marker: 1. TITULO:, TITULO:, **TITULO**:
        title_pattern = r'(?:1\.?)?\s*\*?T[ÍI]TULO\*?:?\s*(.+?)(?=(?:2\.?)?\s*\*?DESCR[IÍ]Ç[ÃA]O|(?:3\.?)?\s*\*?HASHTAGS|$)'
        title_match = re.search(title_pattern, text, re.IGNORECASE | re.DOTALL)
        if title_match:
            metadata["title"] = clean_markdown(title_match.group(1).strip())
            
        # Capture Description (start to Hashtags or Title or End)
        desc_pattern = r'(?:2\.?)?\s*\*?DESCR[IÍ]Ç[ÃA]O\*?:?\s*(.+?)(?=(?:3\.?)?\s*\*?HASHTAGS|(?:1\.?)?\s*\*?T[ÍI]TULO|$)'
        desc_match = re.search(desc_pattern, text, re.IGNORECASE | re.DOTALL)
        if desc_match:
            metadata["description"] = clean_markdown(desc_match.group(1).strip())
            
        # Capture Hashtags (start to Title or Description or End)
        tags_pattern = r'(?:3\.?)?\s*\*?HASHTAGS\*?:?\s*(.+?)(?=(?:1\.?)?\s*\*?T[ÍI]TULO|(?:2\.?)?\s*\*?DESCR[IÍ]Ç[ÃA]O|$)'
        tags_match = re.search(tags_pattern, text, re.IGNORECASE | re.DOTALL)
        if tags_match:
            metadata["hashtags"] = clean_markdown(tags_match.group(1).strip())
        
        # Fallback for simple title if main pattern failed
        if not metadata["title"]:
            simple_title = re.search(r'^T[ÍI]TULO[:\s]+(.+)', text, re.IGNORECASE | re.MULTILINE)
            if simple_title:
                metadata["title"] = clean_markdown(simple_title.group(1).strip())
        
        # Log what we found for debugging
        logger.debug(f"Parsed metadata - title: '{metadata['title'][:50] if metadata['title'] else 'EMPTY'}...'")

        return metadata
