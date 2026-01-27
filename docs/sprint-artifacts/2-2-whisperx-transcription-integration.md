# Story 2.2: WhisperX Transcription Integration

Status: review

## Story

As a User,
I want the system to transcribe the downloaded video using WhisperX,
so that the AI can analyze the content.

## Acceptance Criteria

1.  **Transcription Execution:** The Orchestrator successfully invokes the WhisperX transcription logic from `projeto_cortes` (reusing `src/viral_cuts/transcriber.py`).
2.  **Output Generation:** A transcript file (JSON or SRT) is generated and saved to `videos_output/transcripts` (or similar organized path).
3.  **State Transitions:**
    -   Job status transitions to `TRANSCRIBING` when the process starts.
    -   Job status transitions to `TRANSCRIBED` upon successful completion.
4.  **Error Handling:** Transcription failures (e.g., GPU OOM, missing file) result in a `FAILED` job status and a descriptive error message.
5.  **Resource Management:** The system attempts to use GPU if available, falling back to CPU or handling errors as per configuration.

## Tasks / Subtasks

- [x] **Task 1: Implement Transcription Logic Integration (AC: 1, 2, 5)**
  - [x] Analyze `projeto_cortes/src/viral_cuts/transcriber.py` to understand input/output and dependencies.
  - [x] Create `backend/services/transcription.py` (or similar) to wrap this logic.
  - [x] Implement the call to WhisperX (direct import or subprocess, consistent with `ADR-001`).
  - [x] Ensure output directory `videos_output/transcripts` exists.
- [x] **Task 2: Update Job State Machine (AC: 3)**
  - [x] Update `backend/models/schemas.py` to include `TRANSCRIBING` and `TRANSCRIBED` statuses.
  - [x] Update `backend/orchestrator.py` to handle the transition from `DOWNLOADED` to `TRANSCRIBING`.
- [x] **Task 3: Integrate into Orchestrator Pipeline (AC: 3, 4)**
  - [x] Add the transcription step to the `JobOrchestrator` process flow.
  - [x] Implement error handling to catch exceptions and set `FAILED` status.
  - [x] Ensure the transcript path is stored in the Job model/state.
- [x] **Task 4: Testing (AC: 1-4)**
  - [x] Create integration tests in `backend/tests/test_transcription_integration.py`.
  - [x] Verify successful transcription flow with a mock or small video.
  - [x] Verify error handling scenarios.

## Dev Notes

-   **Integration Strategy:** Reuse `src/viral_cuts/transcriber.py`. If it requires a specific environment or has conflicting dependencies, use `subprocess`.
-   **GPU Usage:** WhisperX is heavy. Ensure the backend process has access to GPU if running locally.
-   **File Paths:** Input comes from `videos_output/raw` (from Story 2.1). Output goes to `videos_output/transcripts`.
-   **Model Loading:** WhisperX models are large. Consider loading them once at startup if using direct import, or accept the load time per job if using subprocess.

### Project Structure Notes

-   `backend/services/transcription.py`: New service wrapper.
-   `videos_output/transcripts`: New output directory.
-   `backend/orchestrator.py`: Update to include the new step.

### References

-   [Source: docs/epics.md#Story-2.2-WhisperX-Transcription-Integration]
-   [Source: docs/architecture.md#Integration-Points]
-   [Source: docs/PRD.md#Video-Processing-Pipeline]

## Dev Agent Record

### Context Reference

- [Story Context](2-2-whisperx-transcription-integration.context.xml)

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

-   Implemented `TranscriptionService` in `backend/services/transcription.py` wrapping `projeto_cortes` logic.
-   Updated `JobStatus` enum and `JobOrchestrator` to handle transcription step.
-   Added integration tests in `backend/tests/test_transcription_integration.py` covering success and failure scenarios.
-   Verified initialization and execution with mocked dependencies.

### File List

-   backend/services/transcription.py
-   backend/models/schemas.py
-   backend/orchestrator.py
-   backend/tests/test_transcription_integration.py

## Dev Notes

### Learnings from Previous Story

**From Story 2-1-youtube-download-integration (Status: review)**

-   **New Service Created**: `JobOrchestrator` in `backend/orchestrator.py` - this is the central coordinator to extend.
-   **File Storage**: Downloads are in `videos_output/raw`. This story should read from there.
-   **State Management**: `JobStatus` enum in `backend/models/schemas.py` needs to be extended.
-   **Background Tasks**: Continue using `BackgroundTasks` or the Orchestrator's async loop to prevent blocking the API.
-   **Testing**: Follow the integration test pattern established in `backend/tests/test_download_integration.py`.

[Source: stories/2-1-youtube-download-integration.md#Dev-Agent-Record]

## Senior Developer Review (AI)

-   **Reviewer:** TarcísioAmaral (AI Agent)
-   **Date:** 2025-12-05
-   **Outcome:** **APPROVE**

### Summary
The implementation successfully integrates the WhisperX transcription logic into the backend orchestrator. The `TranscriptionService` correctly wraps the existing `projeto_cortes` module, and the `JobOrchestrator` manages the new state transitions (`TRANSCRIBING` -> `TRANSCRIBED`). Integration tests cover the success and failure paths using mocks, ensuring the orchestration logic is sound.

### Key Findings
-   **No High or Medium severity issues found.**
-   **Architecture:** The use of `sys.path` modification in `TranscriptionService` to import `projeto_cortes` is consistent with the "Modular Monolith" strategy defined in the architecture, though it remains a point to watch for future refactoring.
-   **Testing:** Tests are well-structured and verify the flow correctly.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :-- | :--- | :--- | :--- |
| 1 | Transcription Execution | **IMPLEMENTED** | `backend/orchestrator.py:88`, `backend/services/transcription.py:70` |
| 2 | Output Generation | **IMPLEMENTED** | `backend/services/transcription.py:77-80` (Saves JSON) |
| 3 | State Transitions | **IMPLEMENTED** | `backend/orchestrator.py:86,91`, `backend/models/schemas.py:64-65` |
| 4 | Error Handling | **IMPLEMENTED** | `backend/orchestrator.py:100`, `backend/services/transcription.py:85-87` |
| 5 | Resource Management | **IMPLEMENTED** | Reuses `projeto_cortes/src/viral_cuts/transcriber.py` which defaults to CUDA. |

**Summary:** 5 of 5 acceptance criteria fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :--- | :--- | :--- | :--- |
| Task 1: Implement Transcription Logic | [x] | **VERIFIED** | `backend/services/transcription.py` created and implemented. |
| Task 2: Update Job State Machine | [x] | **VERIFIED** | `backend/models/schemas.py` updated. |
| Task 3: Integrate into Orchestrator | [x] | **VERIFIED** | `backend/orchestrator.py` updated. |
| Task 4: Testing | [x] | **VERIFIED** | `backend/tests/test_transcription_integration.py` exists and passes. |

**Summary:** 4 of 4 completed tasks verified.

### Test Coverage and Gaps
-   **Coverage:** `backend/tests/test_transcription_integration.py` covers the `TranscriptionService` initialization, successful transcription (mocked), file not found error, and runtime error. It also covers the `JobOrchestrator` flow for success and failure.
-   **Gaps:** No end-to-end test with actual WhisperX execution (due to resource/mocking constraints), which is acceptable for this stage.

### Architectural Alignment
-   Follows the **Modular Monolith** pattern by importing `projeto_cortes` directly.
-   Adheres to the `JobOrchestrator` pattern for coordination.
-   Updates the shared `JobStatus` enum.

### Security Notes
-   Input path (`video_path`) is derived from the downloader's output, minimizing path traversal risks.
-   Output directory creation is handled safely.

### Action Items
**Advisory Notes:**
-   Note: Monitor the `sys.path` modification approach as the project grows; it may become fragile if directory structures change.

