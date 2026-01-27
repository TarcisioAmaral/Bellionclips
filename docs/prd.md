# BellionClips - Product Requirements Document

**Author:** TarcísioAmaral
**Date:** 2025-12-03
**Version:** 1.0

---

## Executive Summary

BellionClips is a unified viral video creation platform that integrates three powerful existing components: a React frontend (`carbonclip-ai`), a viral cuts backend engine (`projeto_cortes`), and a captioning system (`projeto_captions`). The platform automates the entire workflow of transforming a long-form YouTube video into engaging, captioned viral clips (Shorts/Reels/TikToks) with a single click.

### What Makes This Special

**End-to-End Automation with Specialized Engines:** Unlike generic tools, BellionClips leverages specialized, proven engines for each step—WhisperX for high-fidelity transcription, CrewAI for intelligent content curation, and a dedicated captioning engine for aesthetic subtitles—all orchestrated seamlessly. The key differentiator is the **preservation of high-quality, specialized outputs** from each component while offering a unified, simple user experience.

---

## Project Classification

**Technical Type:** Web Application (SaaS)
**Domain:** Content Creation / Media & Entertainment
**Complexity:** High (AI Orchestration, Video Processing)

### Domain Context

The project operates in the high-demand domain of short-form video content creation. Key challenges include:
- **Processing Speed:** Handling large video files and heavy AI models (WhisperX, LLMs) efficiently.
- **Content Quality:** Ensuring the AI selects truly "viral" moments, not just random segments.
- **Aesthetic Quality:** Captions and cuts must meet high visual standards (9:16 aspect ratio, face tracking, dynamic subtitles).
- **Integration Reliability:** Orchestrating multiple complex Python processes (CrewAI, MoviePy, WhisperX) without failure.

---

## Success Criteria

1.  **Seamless Integration:** A user can input a YouTube link in the frontend and receive a list of downloadable, captioned clips without any manual intervention in the backend.
2.  **Functional Parity:** The integrated system must produce clips of the same or better quality as the standalone `projeto_cortes` and `projeto_captions` tools.
3.  **Stability:** The orchestration layer must handle errors gracefully (e.g., download failures, transcription timeouts) and report status back to the frontend.
4.  **Minimal Refactor:** The existing core logic of `projeto_cortes` and `projeto_captions` remains 90%+ intact, with changes limited to input/output interfaces and orchestration hooks.

### Business Metrics

-   **Time-to-Clip:** Average time from link submission to final clip generation.
-   **Success Rate:** Percentage of requests that result in successfully generated clips.
-   **User Retention:** Users returning to create more clips.

---

## Product Scope

### MVP - Minimum Viable Product

-   **Frontend Input:** Simple UI to paste YouTube URL and click "Generate".
-   **Backend Orchestration:** A new API layer (FastAPI) that triggers the pipeline.
-   **Pipeline Steps:**
    1.  **Download:** Fetch video from YouTube.
    2.  **Transcribe:** Use WhisperX (from `projeto_cortes`) to generate word-level timestamps.
    3.  **Curate & Cut:** Use CrewAI (from `projeto_cortes`) to identify viral segments and cut them to 9:16 with face tracking.
    4.  **Metadata:** Generate Title, Description, and Hashtags for each clip.
    5.  **Caption:** Pass the cut clips and transcription to `projeto_captions` to burn in subtitles.
-   **Output:** Display generated clips in the Frontend with metadata and download options.

### Growth Features (Post-MVP)

-   **User Accounts:** Save history of generated clips.
-   **Custom Styles:** Allow users to select caption styles or editing pacing.
-   **Multi-Platform Publish:** Auto-post to TikTok/Instagram/YouTube Shorts.
-   **Advanced Editing:** Manual adjustments to start/end times or captions before final render.

### Vision (Future)

To become the "One-Click Viral Studio" for creators, where a single long-form video feeds an entire month of social media content across all platforms, automatically optimized for engagement.

---

## Domain-Specific Requirements

**AI & Video Processing Constraints:**
-   **GPU Usage:** WhisperX and some video processing require GPU. The system must manage resources to avoid OOM errors if multiple requests come in (queue system).
-   **File Management:** Temporary video files (raw downloads, cuts, final renders) must be managed and cleaned up to prevent disk overflow.
-   **Latency:** Video processing is slow. The UI must support asynchronous polling or WebSockets to show progress (e.g., "Transcribing...", "Cutting...", "Rendering Captions...").

---

## Functional Requirements

### User Interface (Frontend)
-   **FR1:** Users can input a valid YouTube video URL.
-   **FR2:** Users can initiate the video generation process.
-   **FR3:** Users can view real-time status updates of the pipeline (e.g., "Processing", "Completed").
-   **FR4:** Users can view a list of generated clips with their Titles, Descriptions, and Hashtags.
-   **FR5:** Users can play the generated video clips directly in the browser.
-   **FR6:** Users can download the final video files (mp4) and metadata.

### Backend Orchestration
-   **FR7:** The system exposes a REST API to accept video generation requests.
-   **FR8:** The system orchestrates the sequential execution of: Download -> Transcribe -> Cut -> Caption.
-   **FR9:** The system maintains the state of each job (Queued, Processing, Failed, Completed).
-   **FR10:** The system returns structured error messages if any step fails.

### Video Processing Pipeline
-   **FR11:** **Download:** The system downloads the highest quality available video and audio from the provided YouTube link.
-   **FR12:** **Transcription:** The system uses `whisperx` to generate a highly accurate, timestamped transcript of the full video.
-   **FR13:** **Curation (CrewAI):** The system uses the existing CrewAI agents (from `projeto_cortes`) to analyze the transcript and select viral-worthy segments.
-   **FR14:** **Cutting:** The system cuts the selected segments from the source video.
-   **FR15:** **Face Tracking:** The system applies face tracking (from `projeto_cortes`) to keep the speaker centered in a 9:16 vertical frame.
-   **FR16:** **Metadata:** The system generates an optimized Title, Description, and Hashtags for each cut.
-   **FR17:** **Captioning:** The system passes the cut video and its specific transcript segment to `projeto_captions` to generate and burn in subtitles.
-   **FR18:** **Final Output:** The system saves the final captioned video to a public/accessible directory for the frontend to serve.

---

## Non-Functional Requirements

### Performance
-   **NFR1:** The system should support processing videos up to 1 hour in length.
-   **NFR2:** The orchestration overhead should add less than 5 seconds to the total processing time.

### Scalability
-   **NFR3:** The backend should be designed to handle at least 1 concurrent job initially, with a queue for additional requests (due to GPU constraints).

### Integration & Maintainability
-   **NFR4:** **Minimal Intrusion:** Changes to `projeto_cortes` and `projeto_captions` source code must be minimized. Integration should primarily happen via function calls or clean API interfaces.
-   **NFR5:** **CrewAI Standard:** All CrewAI interactions must strictly follow the official documentation and best practices (as per `mcp:context7`).

---

## Innovation & Novel Patterns

**Pattern:** "Agentic Pipeline Preservation"
**Description:** Instead of rewriting the logic into a monolithic script, we treat the existing projects as "black box" services or libraries. The orchestrator acts as the "glue" code. This allows `projeto_cortes` and `projeto_captions` to be updated independently or even swapped out in the future.

---

_This PRD captures the essence of BellionClips - A seamless, automated viral video factory._
