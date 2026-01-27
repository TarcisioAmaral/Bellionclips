# BellionClips - Epic Breakdown

**Author:** TarcísioAmaral
**Date:** 2025-12-03
**Project Level:** MVP
**Target Scale:** Single User (Local)

---

## Overview

This document provides the complete epic and story breakdown for BellionClips, decomposing the requirements from the [PRD](./prd.md) into implementable stories. It incorporates architectural decisions from [architecture.md](./architecture.md) and UX patterns from [ux-design-specification.md](./ux-design-specification.md).

**Living Document Notice:** This is the initial version. It will be updated as implementation progresses.

### Epics Summary
1.  **Epic 1: Foundation & Orchestration Core** - Establish the project structure, FastAPI backend, and React frontend skeleton.
2.  **Epic 2: Video Ingestion & Transcription** - Implement YouTube download and WhisperX transcription integration.
3.  **Epic 3: Intelligent Cutting Pipeline** - Integrate CrewAI for analyzing transcripts and generating video cuts.
4.  **Epic 4: Captioning & Final Export** - Integrate the captioning engine to produce final viral clips.
5.  **Epic 5: Unified Dashboard Experience** - Polish the UI with real-time progress tracking, video playback, and "Cyber-Professional" aesthetics.

---

## Functional Requirements Inventory

-   **FR1:** User can input a YouTube URL.
-   **FR2:** System downloads the video.
-   **FR3:** System transcribes the video using WhisperX.
-   **FR4:** System analyzes transcript to find viral segments (CrewAI).
-   **FR5:** System cuts video segments (MoviePy v2).
-   **FR6:** System generates subtitles for segments.
-   **FR7:** System burns subtitles into video.
-   **FR8:** User can view progress of the job.
-   **FR9:** User can view and download final clips.
-   **FR10:** System manages job state (Queued, Processing, Completed, Failed).

---

## FR Coverage Map

-   **Epic 1:** FR10 (State Management Foundation)
-   **Epic 2:** FR1, FR2, FR3
-   **Epic 3:** FR4, FR5
-   **Epic 4:** FR6, FR7, FR9
-   **Epic 5:** FR8, FR1 (UI Polish), FR9 (UI Polish)

---

## Epic 1: Foundation & Orchestration Core

**Goal:** Establish the technical foundation (Modular Monolith) and the central Orchestrator service to manage job states.

### Story 1.1: Project Initialization & Repo Structure
**As a** Developer,
**I want** to set up the project repository with the defined Modular Monolith structure,
**So that** we have a clean separation between the Frontend, Backend, and Legacy Engines.

**Acceptance Criteria:**
**Given** the existing project folder
**When** I reorganize files according to `architecture.md`
**Then** I should have `backend/`, `carbonclip-ai/`, `projeto_cortes/`, and `projeto_captions/` folders
**And** `backend/` should have a virtual environment and `requirements.txt` with FastAPI
**And** `carbonclip-ai/` should be runnable via `npm run dev`

**Technical Notes:**
-   Follow structure in `architecture.md`.
-   Ensure `projeto_cortes` and `projeto_captions` are preserved as-is (except for necessary imports).

### Story 1.2: FastAPI Orchestrator Skeleton
**As a** Developer,
**I want** to create the basic FastAPI application with a Job Manager,
**So that** we can track the state of video processing tasks.

**Acceptance Criteria:**
**Given** the `backend/` directory
**When** I implement `main.py` and `orchestrator.py`
**Then** I should be able to start the server on port 8000
**And** access `POST /api/jobs` to create a dummy job
**And** access `GET /api/jobs/{id}` to see its status

**Technical Notes:**
-   Implement `Job` model as defined in `architecture.md` (Pydantic).
-   Use in-memory dictionary for storage (MVP).

### Story 1.3: Frontend-Backend Connection
**As a** User,
**I want** the React frontend to communicate with the FastAPI backend,
**So that** I can verify the integration works.

**Acceptance Criteria:**
**Given** the React app and FastAPI server running
**When** I click a "Test Connection" button (temporary) in the UI
**Then** it should call `GET /api/health` (or similar) and display "Connected"
**And** CORS should be configured to allow `localhost:5173`

**Technical Notes:**
-   Configure CORS in `backend/main.py`.
-   Create a simple API client in React.

---

## Epic 2: Video Ingestion & Transcription

**Goal:** Implement the first stage of the pipeline: downloading YouTube videos and generating transcripts using the existing `projeto_cortes` logic.

### Story 2.1: YouTube Download Integration
**As a** User,
**I want** the system to download a video from a provided URL,
**So that** it can be processed locally.

**Acceptance Criteria:**
**Given** a valid YouTube URL submitted to `POST /api/jobs`
**When** the job starts
**Then** the Orchestrator should invoke the download logic from `projeto_cortes`
**And** the video file should appear in `videos_output/raw`
**And** the job status should update to `DOWNLOADING` -> `DOWNLOADED`

**Technical Notes:**
-   Import download function from `projeto_cortes` if possible, or use `subprocess`.
-   Handle invalid URLs gracefully.

### Story 2.2: WhisperX Transcription Integration
**As a** User,
**I want** the system to transcribe the downloaded video using WhisperX,
**So that** the AI can analyze the content.

**Acceptance Criteria:**
**Given** a downloaded video
**When** the pipeline proceeds to the transcription stage
**Then** the Orchestrator should call the WhisperX wrapper from `projeto_cortes`
**And** a `.json` or `.srt` transcript should be generated
**And** the job status should update to `TRANSCRIBING` -> `TRANSCRIBED`

**Technical Notes:**
-   Ensure WhisperX runs on GPU if available (check `architecture.md` prerequisites).
-   Reuse `src/viral_cuts/transcriber.py` logic.

---

## Epic 3: Intelligent Cutting Pipeline

**Goal:** Integrate the core AI logic (CrewAI) to select and cut viral segments.

### Story 3.1: CrewAI Agent Integration
**As a** User,
**I want** the AI agents to analyze the transcript and select viral clips,
**So that** I don't have to manually edit the video.

**Acceptance Criteria:**
**Given** a transcript
**When** the pipeline proceeds to analysis
**Then** the Orchestrator should trigger the CrewAI agents in `projeto_cortes`
**And** they should output a list of selected time ranges (start, end)
**And** the job status should update to `ANALYZING` -> `ANALYZED`

**Technical Notes:**
-   This is the most complex step. Ensure `projeto_cortes` agents are initialized correctly from the Orchestrator.
-   Capture agent logs to `backend/logs/app.log`.

### Story 3.2: Video Cutting with MoviePy v2
**As a** User,
**I want** the system to physically cut the video files based on the selected ranges,
**So that** I have individual clip files.

**Acceptance Criteria:**
**Given** a list of time ranges
**When** the pipeline proceeds to cutting
**Then** the system should use MoviePy v2 to extract segments
**And** resize them to 9:16 vertical format (if required by UX)
**And** save them as individual `.mp4` files in `videos_output/clips`
**And** the job status should update to `CUTTING` -> `CUT_READY`

**Technical Notes:**
-   **CRITICAL:** Use MoviePy v2 syntax (`subclip`, `resize`) to avoid `AttributeError`.
-   Implement face tracking centering if specified in `ux-design-specification.md` (or keep simple center crop for MVP).

---

## Epic 4: Captioning & Final Export

**Goal:** Apply subtitles to the clips using `projeto_captions` and finalize the output.

### Story 4.1: Subtitle Generation & Burning
**As a** User,
**I want** the clips to have accurate, burned-in subtitles,
**So that** they are ready for social media.

**Acceptance Criteria:**
**Given** generated video clips
**When** the pipeline proceeds to captioning
**Then** the Orchestrator should invoke `projeto_captions` for each clip
**And** generate word-level timestamps
**And** burn the text onto the video with the defined style
**And** save final files to `videos_output/final`

**Technical Notes:**
-   Call `caption_generator.py` logic.
-   Ensure fonts are loaded correctly.

### Story 4.2: Metadata Generation (Title/Desc)
**As a** User,
**I want** each clip to have a viral title and description,
**So that** I can post it immediately.

**Acceptance Criteria:**
**Given** a final clip
**When** the process finishes
**Then** the system should generate a `metadata.json` for each clip containing Title, Description, and Hashtags
**And** the Job object should be updated with this metadata

**Technical Notes:**
-   This might already be part of the CrewAI output in Epic 3. Verify and ensure it's accessible via API.

---

## Epic 5: Unified Dashboard Experience

**Goal:** Deliver the "Wow" factor with a premium React UI.

### Story 5.1: Magic Link Input & Progress UI
**As a** User,
**I want** a sleek interface to input the YouTube link and watch the "Transparent AI Pipeline",
**So that** I feel confident the system is working.

**Acceptance Criteria:**
**Given** the `carbonclip-ai` dashboard
**When** I paste a link and hit "Generate"
**Then** I should see the "Pipeline Tracker" (UX Spec) light up
**And** it should show real-time progress (Downloading... Transcribing...) based on API polling

**Technical Notes:**
-   Implement `PipelineTracker` component from UX Spec.
-   Use `useInterval` hook to poll `GET /api/jobs/{id}`.

### Story 5.2: Clip Gallery & Video Player
**As a** User,
**I want** to view and play the generated clips in a grid layout,
**So that** I can review the results.

**Acceptance Criteria:**
**Given** a completed job
**When** I view the dashboard
**Then** I should see a grid of `ClipCard` components
**And** clicking one should open a video player modal
**And** I should be able to download the `.mp4` file

**Technical Notes:**
-   Implement `ClipCard` and `VideoPlayer` from UX Spec.
-   Ensure `GET /api/download/{filename}` works for serving video content.

---

## FR Coverage Matrix

| FR ID | Description | Covered By |
| :--- | :--- | :--- |
| FR1 | Input YouTube URL | Story 2.1, 5.1 |
| FR2 | Download Video | Story 2.1 |
| FR3 | Transcribe Video | Story 2.2 |
| FR4 | Analyze/Viral Segments | Story 3.1 |
| FR5 | Cut Segments | Story 3.2 |
| FR6 | Generate Subtitles | Story 4.1 |
| FR7 | Burn Subtitles | Story 4.1 |
| FR8 | View Progress | Story 5.1 |
| FR9 | View/Download Clips | Story 4.1, 5.2 |
| FR10 | Manage Job State | Story 1.2 |

---

## Summary

This breakdown creates a logical path from **Foundation** -> **Ingestion** -> **Intelligence** -> **Finalization** -> **User Experience**.
-   **Epic 1** ensures the system can run.
-   **Epic 2 & 3** build the core value (getting cuts).
-   **Epic 4** polishes the content.
-   **Epic 5** delivers the premium experience to the user.

All stories are sized for single-session implementation and respect the architectural boundaries defined.

---

## Epic 6: User Management & Monetization

**Goal:** Transform BellionClips from a local MVP to a SaaS-ready platform with user accounts, authentication, and payment processing.

### Story 6.1: PostgreSQL Database Integration
**As a** Developer,
**I want** to migrate from in-memory storage to PostgreSQL,
**So that** user data, jobs, and clips persist across server restarts.

**Acceptance Criteria:**
**Given** the backend with in-memory JobManager
**When** I refactor to use PostgreSQL
**Then** all Job, Clip, and new User data should persist in the database
**And** existing API endpoints should work without breaking changes
**And** the system should connect via SQLAlchemy/asyncpg

**Technical Notes:**
-   Install PostgreSQL 16 locally for development.
-   Create `database.py` for connection management.
-   Create SQLAlchemy models in `models/db_models.py`.
-   Refactor `JobManager` in `orchestrator.py`.
-   Schema includes: users, jobs (with user_id FK), clips, credit_transactions.

### Story 6.2: Google OAuth Authentication
**As a** User,
**I want** to sign in with my Google account,
**So that** I can securely access my clips and manage my subscription.

**Acceptance Criteria:**
**Given** the BellionClips dashboard
**When** I click "Sign in with Google"
**Then** I should be redirected to Google OAuth consent screen
**And** after authorization, I should be logged in with my Google profile
**And** my session should persist with JWT tokens (RS256)

**Technical Notes:**
-   Configure Google Cloud Console OAuth 2.0.
-   Use `authlib` or `python-social-auth` for backend.
-   Implement PKCE flow for security.
-   Store `google_id` and basic profile in users table.
-   Frontend: "Sign in with Google" button.

### Story 6.3: Stripe Payment Integration
**As a** User,
**I want** to upgrade to a paid plan,
**So that** I can process more videos and access premium features.

**Acceptance Criteria:**
**Given** an authenticated free user
**When** I click "Upgrade to PRO"
**Then** I should be redirected to Stripe Checkout
**And** after successful payment, my plan should update to PRO
**And** credits should be added to my account automatically

**Technical Notes:**
-   Create Stripe account with test mode enabled.
-   Configure products: FREE (60 min), STARTER ($15/150 min), PRO ($29/300 min).
-   Implement `/api/checkout/session` endpoint.
-   Configure Stripe webhooks for `checkout.session.completed`.
-   Update `stripe_customer_id` and `plan_type` in users table.

### Story 6.4: Credit System & Usage Tracking
**As a** User,
**I want** to see my remaining credits and usage history,
**So that** I know when I need to upgrade or purchase more.

**Acceptance Criteria:**
**Given** an authenticated user
**When** I view the dashboard
**Then** I should see my current credit balance
**And** when I process a video, credits should be deducted (1 credit = 1 minute)
**And** I should be blocked from processing if credits = 0

**Technical Notes:**
-   Implement `credit_transactions` table for audit trail.
-   Add credit check before job creation.
-   Display credits in frontend header.
-   Implement usage history endpoint.

---

## FR Coverage Matrix (Updated)

| FR ID | Description | Covered By |
| :--- | :--- | :--- |
| FR1 | Input YouTube URL | Story 2.1, 5.1 |
| FR2 | Download Video | Story 2.1 |
| FR3 | Transcribe Video | Story 2.2 |
| FR4 | Analyze/Viral Segments | Story 3.1 |
| FR5 | Cut Segments | Story 3.2 |
| FR6 | Generate Subtitles | Story 4.1 |
| FR7 | Burn Subtitles | Story 4.1 |
| FR8 | View Progress | Story 5.1 |
| FR9 | View/Download Clips | Story 4.1, 5.2 |
| FR10 | Manage Job State | Story 1.2 |
| **FR11** | **User Authentication** | **Story 6.2** |
| **FR12** | **Data Persistence** | **Story 6.1** |
| **FR13** | **Payment Processing** | **Story 6.3** |
| **FR14** | **Credit Management** | **Story 6.4** |

---

## Summary

This breakdown creates a logical path from **Foundation** -> **Ingestion** -> **Intelligence** -> **Finalization** -> **User Experience** -> **Monetization**.
-   **Epic 1** ensures the system can run.
-   **Epic 2 & 3** build the core value (getting cuts).
-   **Epic 4** polishes the content.
-   **Epic 5** delivers the premium experience to the user.
-   **Epic 6** transforms the MVP into a SaaS platform.

All stories are sized for single-session implementation and respect the architectural boundaries defined.

