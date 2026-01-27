# BellionClips Backend API

Backend orchestrator for the BellionClips viral clip generation platform.

## Overview

This FastAPI backend coordinates:
- **projeto_cortes**: Transcription, viral clip selection (CrewAI), video editing, SEO generation
- **projeto_captions**: Subtitle/caption generation and rendering

## Architecture

```
YouTube URL → Download → projeto_cortes → projeto_captions → Return Clips
```

## Installation

1. **Install dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. **Ensure WhisperX API is running:**
```bash
# In projeto_cortes/whisperx-api-server-main or projeto_captions/whisperx-api-server
docker-compose up -d
```

## Running the Server

```bash
cd backend
python main.py
```

Or with uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## API Endpoints

### Generate Clips
```http
POST /api/clips/generate
Content-Type: application/json

{
  "video_url": "https://youtube.com/watch?v=xxxxx"
}
```

**Response:**
```json
{
  "clips": [
    {
      "id": "clip-1",
      "title": "Título Viral",
      "summary": "Resumo do conteúdo",
      "viral_score": 92,
      "duration": "01:30",
      "duration_seconds": 90,
      "start_time": "02:15",
      "end_time": "03:45",
      "status": "ready",
      "video_url": "/api/clips/video/clip-1-captioned.mp4",
      "thumbnail_url": null,
      "metadata": {
        "title": "Título",
        "description": "Descrição SEO",
        "hashtags": "#viral #shorts",
        "transcription": "Transcrição completa...",
        "virality_score": 92
      }
    }
  ],
  "total": 5,
  "processing_time": 45.2
}
```

### Get Video File
```http
GET /api/clips/video/{filename}
```

Returns the video file for download/streaming.

### Health Check
```http
GET /api/clips/health
```

## Project Structure

```
backend/
├── main.py                 # FastAPI application
├── requirements.txt        # Dependencies
├── .env.example            # Environment template
├── routes/
│   └── clips.py           # API endpoints
├── services/
│   ├── youtube.py         # YouTube downloader
│   └── orchestrator.py    # Pipeline coordinator
└── models/
    └── schemas.py         # Pydantic models
```

## Integration with Other Projects

The backend imports and uses:

- **projeto_cortes** (`../projeto_cortes/src/viral_cuts`)
  - Function: `process_video_for_api(video_path)` 
  - Returns: Clip data with video paths, SRT files, metadata
  
- **projeto_captions** (`../projeto_captions`)
  - Class: `CaptionRenderer`
  - Function: Renders captions on videos using SRT files

## CrewAI Configuration

All CrewAI agents and crews remain **completely unchanged**:
- Viral Content Expert (clip selection)
- SEO Copywriter (descriptions/titles)
- All YAML configurations preserved

## Troubleshooting

**Import errors:**
- Ensure projeto_cortes and projeto_captions are in the correct paths
- Check Python path includes parent directory

**WhisperX connection failed:**
- Verify WhisperX API server is running
- Check WHISPERX_API_URL in .env

**Video download fails:**
- Ensure yt-dlp is installed
- Check internet connection
- Verify YouTube URL is valid

## Development

**Auto-reload during development:**
```bash
uvicorn main:app --reload
```

**Check logs:**
All processing steps are logged to console with `[API]` prefix.
