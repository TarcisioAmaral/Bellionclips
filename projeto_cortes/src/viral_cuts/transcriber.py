"""
Transcriber module for audio/video transcription using WhisperX API.
"""

import os
from whisperx_client import WhisperXClient


class Transcriber:
    def __init__(self, api_url=None, device="cuda", batch_size=16, compute_type="float16"):
        """
        Initialize the Transcriber with WhisperX API client.
        
        Args:
            api_url: URL of the WhisperX API server (default: env WHISPERX_API_URL or http://localhost:9000)
            device: Legacy parameter, kept for compatibility (not used with API)
            batch_size: Legacy parameter, kept for compatibility (not used with API)
            compute_type: Legacy parameter, kept for compatibility (not used with API)
        """
        if api_url is None:
            api_url = os.getenv("WHISPERX_API_URL", "http://localhost:9000")
            
        self.api_url = api_url
        self.client = WhisperXClient(base_url=api_url)
        print(f"Initialized Transcriber with WhisperX API at {api_url}")

    def transcribe(self, audio_file):
        """
        Transcribes and diarizes the given audio file using WhisperX API.
        
        Args:
            audio_file: Path to audio or video file
            
        Returns:
            List of segments with start, end, text, and speaker information
        """
        print(f"Transcribing {audio_file} via WhisperX API...")
        
        try:
            # Call the API with diarization enabled
            result = self.client.transcribe(
                audio_path=audio_file,
                language="pt",
                response_format="verbose_json",
                granularities=["segment", "word"],
                align=True,
                diarize=True,
                temperature=0.0,
                suppress_numerals=True,
            )
            
            # VERIFICAÇÃO DE FORMATO DO RESULTADO
            if not isinstance(result, dict) or "segments" not in result:
                print(f"Resposta inesperada ou erro da API: {result}")
                raise RuntimeError("Resposta inválida da API de transcrição. Veja o log acima.")
            
            # Extract segments from the response
            segments = result.get("segments", [])
            
            # Handle case where segments is a dictionary (e.g. from WhisperX API)
            if isinstance(segments, dict):
                if "segments" in segments:
                    segments = segments["segments"]


            
            print(f"Transcription complete. Found {len(segments)} segments.")
            
            # Process segments to ensure they have the expected format
            processed_segments = []
            for seg in segments:
                processed_seg = {
                    'start': seg.get('start', 0.0),
                    'end': seg.get('end', 0.0),
                    'text': seg.get('text', ''),
                    'speaker': seg.get('speaker', 'SPEAKER_00')  # Default speaker if not available
                }
                processed_segments.append(processed_seg)
            
            return processed_segments
            
        except Exception as e:
            print(f"Transcription failed: {e}")
            raise


if __name__ == "__main__":
    # Test stub
    pass
