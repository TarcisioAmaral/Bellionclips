"""
WhisperX API Client

This client communicates with the WhisperX API server running in Docker.
It provides a simple interface for transcribing audio files.
"""

import os
import requests
from typing import List, Dict, Any


class WhisperXClient:
    """Client for WhisperX API Server"""
    
    def __init__(self, base_url: str = "http://localhost:9000"):
        """
        Initialize the WhisperX API client.
        
        Args:
            base_url: The base URL of the WhisperX API server (default: http://localhost:9000)
        """
        self.base_url = base_url.rstrip("/")
        
    def transcribe(
        self,
        audio_path: str,
        model: str | None = None,
        language: str = "pt",
        prompt: str | None = None,
        response_format: str = "verbose_json",
        temperature: float = 0.0,
        granularities: List[str] | None = None,
        hotwords: str | None = None,
        suppress_numerals: bool = True,
        highlight_words: bool = False,
        align: bool = True,
        diarize: bool = True,
        chunk_size: int = 30,
        task: str = "transcribe",
        timeout: int = 600
    ) -> Dict[str, Any]:
        """
        Transcribe an audio file using the WhisperX API.
        
        Args:
            audio_path: Path to the audio file
            model: Whisper model to use (default: server config)
            language: Language code (default: pt)
            prompt: Initial prompt for context
            response_format: Output format (default: verbose_json)
            temperature: Sampling temperature (default: 0.0)
            granularities: Timestamp granularities (default: ["segment", "word"])
            hotwords: Words to favor in transcription
            suppress_numerals: Suppress numeral output (default: True)
            highlight_words: Highlight words in output (default: False)
            align: Enable alignment (default: True)
            diarize: Enable speaker diarization (default: True)
            chunk_size: Processing chunk size in seconds (default: 30)
            task: "transcribe" or "translate" (default: transcribe)
            timeout: Request timeout in seconds (default: 600)
            
        Returns:
            Dictionary with transcription results
        """
        if granularities is None:
            granularities = ["segment", "word"]
            
        url = f"{self.base_url}/v1/audio/transcriptions"
        
        if not os.path.isfile(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        # Build form data
        form_data = self._build_form_data(
            model=model,
            language=language,
            prompt=prompt,
            response_format=response_format,
            temperature=temperature,
            granularities=granularities,
            hotwords=hotwords,
            suppress_numerals=suppress_numerals,
            highlight_words=highlight_words,
            align=align,
            diarize=diarize,
            chunk_size=chunk_size,
            task=task,
        )
        
        # Determine MIME type
        filename = os.path.basename(audio_path)
        ext = os.path.splitext(filename)[1].lower()
        mime_types = {
            ".wav": "audio/wav",
            ".mp3": "audio/mpeg",
            ".m4a": "audio/mp4",
            ".flac": "audio/flac",
            ".ogg": "audio/ogg",
            ".webm": "audio/webm",
            ".mp4": "video/mp4",
            ".mov": "video/quicktime",
            ".mkv": "video/x-matroska",
        }
        mime = mime_types.get(ext, "application/octet-stream")
        
        # Make request
        with open(audio_path, "rb") as f:
            files = {"file": (filename, f, mime)}
            response = requests.post(url, data=form_data, files=files, timeout=timeout)
        
        if response.status_code != 200:
            try:
                error = response.json()
            except Exception:
                error = response.text
            raise RuntimeError(f"API request failed ({response.status_code}): {error}")
        
        # Return parsed JSON for structured formats
        if response_format in ("json", "verbose_json", "vtt_json"):
            return response.json()
        else:
            return {"text": response.text}
    
    def _build_form_data(
        self,
        model: str | None,
        language: str,
        prompt: str | None,
        response_format: str,
        temperature: float,
        granularities: List[str],
        hotwords: str | None,
        suppress_numerals: bool,
        highlight_words: bool,
        align: bool,
        diarize: bool,
        chunk_size: int,
        task: str,
    ) -> List[tuple]:
        """Build form data for the API request"""
        data = []
        
        if model:
            data.append(("model", model))
        if language:
            data.append(("language", language))
        if prompt:
            data.append(("prompt", prompt))
        
        data.append(("response_format", response_format))
        data.append(("temperature", str(temperature)))
        
        # timestamp_granularities[]
        for g in granularities:
            data.append(("timestamp_granularities[]", g))
        
        data.append(("stream", "false"))
        
        if hotwords:
            data.append(("hotwords", hotwords))
        
        data.append(("suppress_numerals", "true" if suppress_numerals else "false"))
        data.append(("highlight_words", "true" if highlight_words else "false"))
        data.append(("align", "true" if align else "false"))
        data.append(("diarize", "true" if diarize else "false"))
        data.append(("chunk_size", str(chunk_size)))
        data.append(("task", task))
        
        return data
    
    def healthcheck(self) -> Dict[str, Any]:
        """Check if the API server is healthy"""
        url = f"{self.base_url}/healthcheck"
        response = requests.get(url, timeout=5)
        return response.json()
