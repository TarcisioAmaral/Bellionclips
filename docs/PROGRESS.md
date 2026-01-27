# BellionClips - Project Progress Report

**Last Updated:** 2025-12-12 (18:13)  
**Status:** ✅ Core Pipeline Functional + Face Tracking

---

## 🎯 Project Overview

BellionClips is an AI-powered video repurposing platform that automatically transforms long-form YouTube videos into viral short-form clips with captions and SEO metadata.

---

## ✅ Completed & Working Features

### Backend Pipeline (`/backend`)

| Feature | Status | Description |
|---------|--------|-------------|
| YouTube Download | ✅ Working | Downloads videos via `yt-dlp` (v2025.12.8) |
| Audio Transcription | ✅ Working | WhisperX API integration at port 9000 |
| Viral Clip Detection | ✅ Working | CrewAI agents identify viral segments |
| Video Cutting | ✅ Working | MoviePy crops to 9:16 @ 1080x1920 |
| **Face Tracking** | ✅ Working | MediaPipe detects faces + centers crop |
| Caption Overlay | ✅ Working | Dynamic captions with animations |
| SEO Metadata | ✅ Working | AI-generated title, description, hashtags |
| Video Streaming | ✅ Working | HTTP Range support (206 Partial Content) |
| Job Orchestration | ✅ Working | Full async pipeline coordination |
| Timestamp Validation | ✅ Working | Validates clips against video duration |

### Frontend (`/carbonclip-ai`)

| Feature | Status | Description |
|---------|--------|-------------|
| URL Input | ✅ Working | Magic link input with validation |
| Job Polling | ✅ Working | Real-time status updates |
| Clip Gallery | ✅ Working | Grid display of generated clips |
| Video Player | ✅ Working | Native controls + custom UI |
| Metadata Display | ✅ Working | Title, description, hashtags shown |
| Transcript Panel | ✅ Working | Clickable segments with timestamps |
| Download Button | ✅ Working | Direct MP4 download |
| Flow Reset | ✅ Working | "Novo Vídeo" button to restart flow |
| Cancel Pipeline | ✅ Working | "Cancelar e voltar" during processing |

### CrewAI Integration (`/projeto_cortes`)

| Feature | Status | Description |
|---------|--------|-------------|
| ViralCutsCrew | ✅ Working | Identifies viral segments from transcript |
| SeoCrew | ✅ Working | Generates SEO copy per clip |
| JSON Parsing | ✅ Working | Robust multi-strategy extraction |

---

## 🔧 Recent Bug Fixes (Session 2025-12-12)

### YouTube Download Issues
1. **HTTP 403 Forbidden** → Updated `yt-dlp` from v2023.11.16 to v2025.12.8
2. **File Lock on Windows** → Added `overwrites: True` and `hls_prefer_native: False` options
3. **M3U8 Fixup Error** → Better format selection to prefer MP4 over HLS streams

### Timestamp Validation
4. **Invalid Timestamps** → Added validation in `orchestrator.py` before cutting
5. **Clips Exceeding Duration** → Auto-clamp `end_time` and skip invalid clips
6. **Double Validation** → Added backup validation in `cutting.py`

### Frontend UX
7. **Flow Reset** → Added `resetJobState()` function to clear job state
8. **Novo Vídeo Button** → Allows users to start new generation after viewing clips
9. **Cancel Button** → Allows users to cancel during pipeline processing
10. **Hook Reset** → Added `resetState()` to `useJobPolling.ts` hook

### Face Tracking (New Feature)
11. **Face Detection** → Integrated MediaPipe face detection in `cutting.py`
12. **Centered Crop** → Clips now center on detected face instead of center of frame
13. **Static Crop** → Samples 3 frames, calculates average position, applies fixed crop (no jitter)
14. **Fallback** → Uses center crop when no face is detected

### Clip Quality & Hooks (New - 2025-12-12)
15. **Safety Buffers** → Added +0.3s start buffer and +1.5s end buffer to avoid cutting words
16. **Hook Strategy** → Enhanced `tasks_viral.yaml` with explicit hook identification techniques
17. **Finalization Rules** → Added rules to never cut clips mid-word or mid-sentence
18. **Agent Backstory** → Reinforced hook obsession and proper clip endings in agent persona
19. **Deep Curation** → Added 3-step curation process: arc mapping, independence validation, overlap check
20. **Anti-Overlap Rules** → Clips must have 30s minimum separation, no complementary clips allowed
21. **Timestamp Enforcement** → AI MUST use exact timestamps from transcript (no invented times)
22. **transcript_excerpt Field** → New JSON field requires AI to copy exact transcript segments as proof
23. **REGRA DE OURO** → Agent backstory now emphasizes: "NEVER invent timestamps, use transcription exactly"

---

## 🔧 Previous Bug Fixes (Session 2025-12-11)

1. **Video Black Screen** → Fixed pixel format (`yuv420p`) and even dimensions
2. **Missing Metadata** → Fixed SEO task prompt and regex parser
3. **Filename Collision** → Each clip now has unique filename
4. **Width Not Divisible by 2** → Enforced even dimensions for H.264

---

## 📁 Project Structure

```
pipes/
├── backend/                 # FastAPI server (port 8001)
│   ├── main.py              # API routes + video streaming
│   ├── orchestrator.py      # Job pipeline coordination + validation
│   ├── models.py            # Pydantic data models
│   ├── services/
│   │   ├── analysis.py      # CrewAI integration
│   │   ├── captioning.py    # Caption overlay
│   │   ├── cutting.py       # Video cropping + face tracking (MediaPipe)
│   │   ├── youtube.py       # YouTube download (yt-dlp)
│   │   └── transcription.py # WhisperX integration
│   └── routes/
│       ├── clips.py
│       └── youtube.py
│
├── carbonclip-ai/           # React frontend (port 3001)
│   ├── App.tsx              # Main application + resetJobState
│   ├── components/
│   │   ├── VideoPlayerModal.tsx  # Video player with controls
│   │   ├── ClipCard.tsx
│   │   └── ...
│   └── hooks/
│       └── useJobPolling.ts # Polling hook + resetState
│
├── projeto_cortes/          # CrewAI viral detection
│   └── src/viral_cuts/
│       ├── crew.py          # Agent definitions
│       └── config/
│           ├── agents_viral.yaml
│           ├── tasks_viral.yaml
│           └── tasks_seo.yaml
│
├── videos_output/           # Generated files
│   ├── raw/                 # Downloaded YouTube videos
│   ├── clips/               # Cut clips (pre-caption)
│   └── final/               # Captioned clips (ready to serve)
│
└── docs/                    # Documentation
    └── PROGRESS.md          # This file
```

---

## 🚀 How to Run

### Prerequisites
- Python 3.10+
- Node.js 18+
- WhisperX API running on port 9000
- FFmpeg installed
- yt-dlp v2025.12.8+ (`pip install --upgrade yt-dlp`)

### Backend
```bash
cd pipes/backend
python main.py
# Runs on http://localhost:8001
```

### Frontend
```bash
cd pipes/carbonclip-ai
npm run dev
# Runs on http://localhost:3001
```

---

## 📋 Next Steps (Pending)

- [ ] Thumbnail generation
- [ ] User authentication
- [ ] Cloud storage integration
- [ ] Batch processing
- [ ] Export to social platforms
- [ ] Install JavaScript runtime (deno) for better yt-dlp compatibility

---

## 🏆 Approvals

| Component | Approved By | Date |
|-----------|-------------|------|
| Core Pipeline | TarcísioAmaral | 2025-12-12 |
| Video Playback | TarcísioAmaral | 2025-12-12 |
| Metadata Generation | TarcísioAmaral | 2025-12-12 |
| Flow Reset UI | TarcísioAmaral | 2025-12-12 |
| Timestamp Validation | TarcísioAmaral | 2025-12-12 |
| Face Tracking | TarcísioAmaral | 2025-12-12 |
