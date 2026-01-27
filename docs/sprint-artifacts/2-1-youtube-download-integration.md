# Story 2.1: YouTube Download Integration

Status: review

## Story

As a User,
I want the system to download a video from a provided URL,
so that it can be processed locally.

## Acceptance Criteria

1.  **API Submission:** The `POST /api/jobs` endpoint accepts a valid YouTube URL in the request body.
2.  **Download Execution:** The Orchestrator successfully invokes the download logic from `projeto_cortes` (via import or subprocess).
3.  **File Storage:** The downloaded video file is saved to `videos_output/raw` with a unique filename (or ID-based name).
4.  **State Transitions:**
    -   Job status transitions to `DOWNLOADING` when the process starts.
    -   Job status transitions to `DOWNLOADED` upon successful completion.
5.  **Error Handling:** Invalid URLs or download failures result in a `FAILED` job status and a descriptive error message.

## Tasks / Subtasks

- [x] **Task 1: Implement Download Logic Integration (AC: 2, 3)**
  - [x] Identify the download function in `projeto_cortes/src/viral_cuts` (or equivalent).
  - [x] Create a wrapper in `backend/orchestrator.py` to invoke this function.
  - [x] Ensure the output directory `videos_output/raw` exists or is created.
- [x] **Task 2: Update Job State Machine (AC: 4)**
  - [x] Update `backend/models.py` (if needed) to include `DOWNLOADING` and `DOWNLOADED` statuses.
  - [x] Implement state transition logic in `backend/orchestrator.py`.
- [x] **Task 3: Connect API Endpoint (AC: 1, 5)**
  - [x] Update `POST /api/jobs` in `backend/routes/jobs.py` (or `main.py`) to trigger the download task (background task).
  - [x] Add validation for YouTube URLs (regex or library check).
  - [x] Implement error handling to catch download exceptions and update job status to `FAILED`.

## Dev Notes

-   **Integration Strategy:** Prefer importing the download function directly from `projeto_cortes` if it's a clean Python function. If it has complex global state or dependencies, use `subprocess.run` as per `ADR-001`.
-   **Async Processing:** The download is a long-running operation. It MUST be run as a background task (FastAPI `BackgroundTasks`) so the API returns the Job ID immediately.
-   **File Naming:** Ensure the filename is stored in the Job model so subsequent steps know what to process.

### Project Structure Notes

-   `backend/orchestrator.py`: Core logic location.
-   `videos_output/raw`: Target directory for downloads.
-   `projeto_cortes`: Source of download logic.

### References

-   [Source: docs/epics.md#Story-2.1-YouTube-Download-Integration]
-   [Source: docs/architecture.md#Integration-Points]
-   [Source: docs/PRD.md#Video-Processing-Pipeline]

## Dev Agent Record

### Context Reference

- [Story Context](2-1-youtube-download-integration.context.xml)

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

- Implemented `JobOrchestrator` in `backend/orchestrator.py` to handle background processing.
- Updated `backend/services/youtube.py` to save files to `videos_output/raw`.
- Added `DOWNLOADING` and `DOWNLOADED` statuses to `JobStatus` in `backend/models/schemas.py`.
- Integrated `JobOrchestrator` into `backend/main.py` and added `BackgroundTasks` to `create_job` endpoint.
- Added Pydantic validator for YouTube URLs.
- Created integration tests in `backend/tests/test_download_integration.py`.

### File List

- backend/models/schemas.py
- backend/services/youtube.py
- backend/orchestrator.py
- backend/main.py
- backend/tests/test_download_integration.py

## Dev Notes

### Learnings from Previous Story

**From Story 1.3 (Status: done)**

-   **Port Configuration:** Backend is on port 8002.
-   **CORS:** Already configured for frontend integration.
-   **Entry Point:** `backend/main.py` is the main entry point.

[Source: stories/1-3-frontend-backend-connection.md#Dev-Agent-Record]

## Senior Developer Review (AI)

### Reviewer: TarcísioAmaral
### Date: 2025-12-04
### Outcome: Approve

**Justification:** The implementation fully satisfies all acceptance criteria. The code is clean, follows the architectural patterns (JobOrchestrator, Pydantic models), and includes comprehensive integration tests.

### Summary

The story implementation successfully integrates the YouTube download functionality into the backend. The use of `BackgroundTasks` ensures the API remains responsive, and the `JobOrchestrator` pattern provides a solid foundation for future pipeline steps.

### Key Findings

-   **High:** None.
-   **Medium:** None.
-   **Low:** None.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | API Submission | **IMPLEMENTED** | `backend/main.py:97`, `backend/models/schemas.py:91` |
| 2 | Download Execution | **IMPLEMENTED** | `backend/orchestrator.py:73`, `backend/services/youtube.py:16` |
| 3 | File Storage | **IMPLEMENTED** | `backend/orchestrator.py:54` (Output dir set to `../videos_output/raw`) |
| 4 | State Transitions | **IMPLEMENTED** | `backend/orchestrator.py:63` (DOWNLOADING), `backend/orchestrator.py:79` (DOWNLOADED) |
| 5 | Error Handling | **IMPLEMENTED** | `backend/orchestrator.py:84-86` (Catches exceptions, sets FAILED) |

**Summary:** 5 of 5 acceptance criteria fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :--- | :--- | :--- | :--- |
| 1. Implement Download Logic | [x] | **VERIFIED** | `backend/services/youtube.py`, `backend/orchestrator.py` |
| 2. Update Job State Machine | [x] | **VERIFIED** | `backend/models/schemas.py`, `backend/orchestrator.py` |
| 3. Connect API Endpoint | [x] | **VERIFIED** | `backend/main.py`, `backend/models/schemas.py` |

**Summary:** 3 of 3 completed tasks verified.

### Test Coverage and Gaps

-   **Coverage:** `backend/tests/test_download_integration.py` covers success path, invalid URL validation, and download failure handling.
-   **Gaps:** None identified for this scope.

### Architectural Alignment

-   Follows the **Modular Monolith** pattern with `JobOrchestrator` coordinating the work.
-   Uses `BackgroundTasks` for long-running operations as required.
-   Data models updated appropriately in `schemas.py`.

### Security Notes

-   **Input Validation:** YouTube URL validator added to `CreateJobRequest` prevents arbitrary URL processing.
-   **File System:** Output directory is hardcoded/configured, preventing path traversal via user input (URL is only used by yt-dlp).

### Best-Practices and References

-   [FastAPI Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)
-   [Pydantic Validators](https://docs.pydantic.dev/latest/usage/validators/)

### Action Items

**Code Changes Required:**
- None.

**Advisory Notes:**
- Note: Ensure `videos_output/raw` directory permissions are correct in production environment.
- Note: Consider adding a timeout to the `yt-dlp` call in future iterations to prevent hung processes.
