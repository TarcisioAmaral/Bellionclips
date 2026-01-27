"""
Transcript Correction Service

Correct transcript ortography using Google Gemini API.
Preserves original timestamps while correcting text.

Ported from: auto-edit-video/correction.py
"""

import os
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# Try to import Gemini SDK
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("google-generativeai not installed. Transcript correction will be disabled.")


class TranscriptCorrectionService:
    """
    Correct transcript ortography using Google Gemini.
    
    Preserves original word timestamps while correcting:
    - Spelling errors
    - Punctuation
    - Common transcription mistakes
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the TranscriptCorrectionService.
        
        Args:
            api_key: Google Gemini API key (uses env if not provided)
        """
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.model = None
        
        if not GEMINI_AVAILABLE:
            logger.warning("Gemini SDK not available. Correction disabled.")
            return
        
        if not self.api_key:
            logger.warning("No Gemini API key provided. Correction disabled.")
            return
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel("gemini-2.0-flash")
            logger.info("TranscriptCorrectionService initialized with Gemini")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            self.model = None
    
    def correct_transcript(
        self, 
        words: List[Dict],
        language: str = "pt"
    ) -> List[Dict]:
        """
        Correct ortography in transcript words.
        
        Args:
            words: List of word dicts with 'word', 'start', 'end' keys
            language: Language code for correction (default: pt)
            
        Returns:
            Corrected words with original timestamps preserved
        """
        if not self.model:
            logger.warning("Gemini not configured, returning original transcript")
            return words
        
        if not words:
            return words
        
        # Build text from words
        text = " ".join([w.get('word', '') for w in words])
        
        logger.info(f"Correcting transcript ({len(words)} words, {len(text)} chars)")
        
        prompt = f"""
Corrija a ortografia e pontuação do seguinte texto transcrito de áudio em {language}.

REGRAS:
1. Mantenha o MESMO número de palavras
2. Não adicione ou remova palavras
3. Apenas corrija erros de ortografia e pontuação
4. Se uma palavra estiver correta, mantenha-a
5. Retorne APENAS as palavras corrigidas, separadas por espaço
6. Não adicione explicações ou formatação

TEXTO ORIGINAL:
{text}

TEXTO CORRIGIDO:
"""
        
        try:
            response = self.model.generate_content(prompt)
            corrected_text = response.text.strip()
            
            # Split corrected text into words
            corrected_words = corrected_text.split()
            
            # Verify same length
            if len(corrected_words) != len(words):
                logger.warning(
                    f"Word count mismatch: original={len(words)}, corrected={len(corrected_words)}. "
                    f"Keeping original."
                )
                return words
            
            # Apply corrections while preserving timestamps
            result = []
            for original, corrected in zip(words, corrected_words):
                result.append({
                    'word': corrected,
                    'start': original.get('start', 0),
                    'end': original.get('end', 0)
                })
            
            logger.info(f"Correction complete. Applied {sum(1 for o, c in zip(words, result) if o.get('word') != c.get('word'))} fixes.")
            return result
            
        except Exception as e:
            logger.error(f"Gemini correction failed: {e}")
            return words
    
    def correct_segments(
        self, 
        segments: List[Dict],
        language: str = "pt"
    ) -> List[Dict]:
        """
        Correct ortography in transcript segments (preserving structure).
        
        Args:
            segments: List of segments with 'text' and optional 'words' keys
            language: Language code for correction (default: pt)
            
        Returns:
            Corrected segments with original timestamps preserved
        """
        if not self.model:
            return segments
        
        result = []
        
        for seg in segments:
            corrected_seg = seg.copy()
            
            # Correct words if present
            if 'words' in seg:
                corrected_words = self.correct_transcript(seg['words'], language)
                corrected_seg['words'] = corrected_words
                # Update segment text from corrected words
                corrected_seg['text'] = " ".join([w.get('word', '') for w in corrected_words])
            else:
                # Correct segment text directly
                if seg.get('text'):
                    # Create temporary word list for correction
                    temp_words = [{'word': w, 'start': 0, 'end': 0} for w in seg['text'].split()]
                    corrected = self.correct_transcript(temp_words, language)
                    corrected_seg['text'] = " ".join([w.get('word', '') for w in corrected])
            
            result.append(corrected_seg)
        
        return result
    
    def is_available(self) -> bool:
        """Check if correction service is available"""
        return self.model is not None
