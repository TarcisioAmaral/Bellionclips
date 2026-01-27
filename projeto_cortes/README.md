# Viral Cuts SaaS

Automated viral clip generator using AI. This tool takes long-form videos, transcribes them with WhisperX, identifies viral moments using CrewAI, and automatically edits them into 9:16 vertical videos with face tracking.

## Features
- **Transcription**: Uses WhisperX for state-of-the-art accuracy and speaker diarization.
- **AI Curation**: A CrewAI agent acts as a "Viral Content Expert" to pick the best clips.
- **Smart Editing**: Automatically crops to 9:16 and keeps the speaker centered using MediaPipe face tracking.

## Installation

1.  **Prerequisites**:
    - Python 3.10+
    - FFmpeg installed and on your system PATH.
    - CUDA-capable GPU recommended for WhisperX.

2.  **Install Dependencies**:
    ```bash
    pip install .
    ```

3.  **Environment Setup**:
    - Rename `.env.example` to `.env`.
    - Add your `OPENAI_API_KEY`.

## Usage

1.  Place your video files (`.mp4`, `.mov`, `.mkv`) in the `videos_input` folder.
2.  Run the processing script:
    ```bash
    python src/viral_cuts/main.py
    ```
    Or use the provided `run.bat` script on Windows.
3.  Find your viral clips in the `videos_output` folder.

## Project Structure
- `src/viral_cuts`: Source code.
- `videos_input`: Input directory.
- `videos_output`: Output directory.
