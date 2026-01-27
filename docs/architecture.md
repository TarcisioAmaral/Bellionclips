# Architecture

## Executive Summary

BellionClips adopts a **Modular Monolith** architecture with a central **FastAPI Orchestrator**. This approach preserves the integrity of the existing `projeto_cortes` (Viral Cuts) and `projeto_captions` (Subtitles) systems by treating them as specialized sub-modules, while providing a unified REST API for the `carbonclip-ai` (React) frontend. This design ensures minimal refactoring of working legacy code while enabling a modern, reactive user experience.

## Project Initialization

The project is already initialized with the following components:
-   **Frontend:** `carbonclip-ai` (React + Vite)
-   **Orchestrator:** `backend` (FastAPI)
-   **Engines:** `projeto_cortes` (CrewAI/WhisperX), `projeto_captions` (Python scripts)

## Decision Summary

| Category | Decision | Version | Affects Epics | Rationale |
| -------- | -------- | ------- | ------------- | --------- |
| **Backend Framework** | FastAPI | 0.109+ | All Backend | Native async support for long-running AI tasks; easy integration with existing Python codebases. |
| **Frontend Framework** | React + Vite | 18.2+ | All Frontend | High performance, rich ecosystem, matches existing `carbonclip-ai` setup. |
| **UI Library** | shadcn/ui | Latest | UX/UI | Provides the premium "wow" factor with accessible, customizable components. |
| **Orchestration Pattern** | Centralized Controller | N/A | Core Logic | A single `OrchestratorService` manages the state machine and calls sub-modules, preventing logic fragmentation. |
| **Inter-Process Comm** | Direct Module Import / Subprocess | N/A | Pipeline | `projeto_cortes` and `projeto_captions` are invoked as libraries or via `subprocess` to avoid overhead of microservices. |
| **State Management** | In-Memory + File System | N/A | Job Tracking | Simple job tracking using file-based persistence (JSON) for MVP; scalable to Redis later. |
| **Video Processing** | MoviePy v2 | 2.0+ | Editing | Standardizing on MoviePy v2 to resolve existing `AttributeError` issues and ensure compatibility. |

## Project Structure

```
c:/Users/Oasis/Desktop/projetos/BELLION/OpusClip-COPY/pipes/
├── backend/                  # [NEW] Central Orchestrator
│   ├── main.py               # FastAPI Entry point
│   ├── orchestrator.py       # Core logic coordinating the pipeline
│   ├── models.py             # Pydantic models for API requests/responses
│   └── routes/               # API endpoints
├── carbonclip-ai/            # [EXISTING] Frontend Application
│   ├── src/
│   │   ├── components/       # Shadcn UI components
│   │   ├── hooks/            # React hooks for API polling
│   │   └── App.tsx           # Main UI
├── projeto_cortes/           # [EXISTING] Viral Cuts Engine
│   ├── src/
│   │   └── viral_cuts/       # Core logic (transcription, cutting)
│   └── videos_output/        # Shared output directory
├── projeto_captions/         # [EXISTING] Subtitle Engine
│   └── caption_generator.py  # Captioning logic
└── docs/                     # Documentation
    ├── prd.md
    ├── ux-design-specification.md
    └── architecture.md
```

## Epic to Architecture Mapping

| Epic | Component | Responsibility |
| :--- | :--- | :--- |
| **E1: Pipeline Orchestration** | `backend/orchestrator.py` | Manages the sequence: Download -> Transcribe -> Cut -> Caption. |
| **E2: Frontend Dashboard** | `carbonclip-ai` | Provides the UI for inputting links and viewing progress/results. |
| **E3: Viral Cuts Generation** | `projeto_cortes` | Handles video download, WhisperX transcription, and CrewAI cutting. |
| **E4: Captioning Integration** | `projeto_captions` | Generates and burns subtitles onto the final clips. |

## Technology Stack Details

### Core Technologies

-   **Language:** Python 3.10+ (Backend/AI), TypeScript (Frontend).
-   **AI/ML:** CrewAI (Agents), WhisperX (Transcription), Google Gemini (LLM).
-   **Video:** MoviePy v2, FFmpeg.
-   **API:** REST (FastAPI).

### Integration Points

1.  **Frontend <-> Backend:**
    -   **Protocol:** HTTP/REST.
    -   **Endpoints:**
        -   `POST /api/jobs`: Submit a new YouTube URL.
        -   `GET /api/jobs/{id}`: Poll for status and progress.
        -   `GET /api/jobs/{id}/clips`: Retrieve list of generated clips.
        -   `GET /api/download/{filename}`: Serve video files.

2.  **Backend <-> Engines:**
    -   **Pattern:** The `Orchestrator` imports `projeto_cortes` modules directly where possible. If strict isolation is needed (due to dependency conflicts), it uses `subprocess.run()` to execute them as separate scripts, passing arguments via CLI or JSON config files.
    -   **Shared Storage:** All engines read/write to a common `videos_output` directory to pass large video files without serialization overhead.

## Implementation Patterns

### Error Handling
-   **Backend:** Global exception handler in FastAPI. All errors return standard JSON: `{ "error": true, "message": "...", "code": "..." }`.
-   **Pipeline:** Each step (Transcribe, Cut, Caption) is wrapped in `try/catch`. Failures update the Job Status to `FAILED` with a descriptive error message.

### Logging Strategy
-   **Format:** Structured logging (JSON) preferred, but standard Python logging with timestamps is acceptable for MVP.
-   **Location:** `backend/logs/app.log`.
-   **Frontend:** Console logs for dev, toast notifications for user-facing errors.

## Consistency Rules

### Naming Conventions
-   **API:** `snake_case` for JSON properties, `kebab-case` for URLs.
-   **Python:** `snake_case` for functions/variables, `PascalCase` for classes.
-   **Files:** `snake_case.py` (Python), `PascalCase.tsx` (React components).

### Code Organization
-   **Separation of Concerns:** UI components do NOT contain business logic. Use custom hooks (e.g., `useJobStatus`) for logic.
-   **Backend:** Routes delegate immediately to `OrchestratorService`. No heavy logic in route handlers.

## Data Architecture

**Job Model (In-Memory/JSON):**
```json
{
  "id": "uuid-string",
  "youtube_url": "https://...",
  "status": "PROCESSING", // QUEUED, PROCESSING, COMPLETED, FAILED
  "progress": 45, // 0-100
  "current_stage": "transcribing", // downloading, transcribing, cutting, captioning
  "clips": [
    {
      "filename": "clip_1.mp4",
      "title": "Viral Moment",
      "duration": 45
    }
  ],
  "created_at": "timestamp"
}
```

## API Contracts

### `POST /api/jobs`
-   **Request:** `{ "url": "https://youtube.com/..." }`
-   **Response:** `{ "job_id": "123", "status": "QUEUED" }`

### `GET /api/jobs/{id}`
-   **Response:** Returns full Job Model.

## Security Architecture
-   **CORS:** Configured to allow requests only from the frontend origin.
-   **Input Validation:** Pydantic models validate YouTube URLs before processing.

## Performance Considerations
-   **Concurrency:** Video processing is CPU/GPU intensive. The MVP will process jobs **sequentially** (one at a time) or use a simple `asyncio` semaphore to limit concurrency to 1 to prevent system freeze.
-   **Timeouts:** Increase server timeouts (e.g., Uvicorn) to accommodate long-running requests if synchronous (though polling is preferred).

## Deployment Architecture
-   **Local:** User runs `start.bat` (or similar) which launches both Backend (Port 8000) and Frontend (Port 5173).

## Development Environment

### Prerequisites
-   Python 3.10+
-   Node.js 18+
-   FFmpeg installed and in PATH.
-   CUDA Toolkit (optional, for GPU acceleration).

### Setup Commands
```bash
# Backend
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd carbonclip-ai
npm install
npm run dev
```

## Architecture Decision Records (ADRs)

**ADR-001: Use of Subprocess for Legacy Integration**
-   **Context:** `projeto_cortes` and `projeto_captions` are complex legacy projects.
-   **Decision:** Use `subprocess` or direct import to invoke them.
-   **Consequences:** Avoids rewriting them as microservices. Keeps them decoupled.

**ADR-002: Polling vs WebSockets**
-   **Context:** User needs progress updates.
-   **Decision:** Short Polling (every 2s).
-   **Consequences:** Simpler to implement than WebSockets for MVP. Sufficient for the expected user load (single user).

---

_Generated by BMAD Decision Architecture Workflow v1.0_
_Date: 2025-12-03_
_For: TarcísioAmaral_
