# Story 3.1: CrewAI Agent Integration

Status: review

## Story

As a User,
I want the AI agents to analyze the transcript and select viral clips,
so that I don't have to manually edit the video.

## Acceptance Criteria

1.  **Agent Execution:** The Orchestrator successfully triggers the CrewAI agents from `projeto_cortes` (reusing existing agent logic) to analyze the transcript.
2.  **Viral Segment Selection:** The agents output a structured list of selected time ranges (start, end) identifying viral segments.
3.  **State Transitions:**
    -   Job status transitions to `ANALYZING` when the agent process starts.
    -   Job status transitions to `ANALYZED` upon successful completion.
4.  **Log Capture:** Agent execution logs are captured and directed to `backend/logs/app.log` (or similar) for debugging.
5.  **Error Handling:** Agent failures (e.g., API errors, parsing failures) result in a `FAILED` job status and a descriptive error message.

## Tasks / Subtasks

- [x] **Task 1: Implement Analysis Logic Integration (AC: 1, 2, 4)**
  - [x] Analyze `projeto_cortes` agent invocation logic to understand inputs (transcript) and outputs (time ranges).
  - [x] Create `backend/services/analysis.py` (or similar) to wrap the CrewAI execution.
  - [x] Implement the call to CrewAI (direct import via `sys.path` modification as per established pattern).
  - [x] Ensure output (time ranges) is parsed and stored in the Job model (in-memory or file).
  - [x] Configure logging to capture CrewAI output.
- [x] **Task 2: Update Job State Machine (AC: 3)**
  - [x] Update `backend/models/schemas.py` to include `ANALYZING` and `ANALYZED` statuses.
  - [x] Update `backend/orchestrator.py` to handle the transition from `TRANSCRIBED` to `ANALYZING`.
- [x] **Task 3: Integrate into Orchestrator Pipeline (AC: 3, 5)**
  - [x] Add the analysis step to the `JobOrchestrator` process flow.
  - [x] Implement error handling to catch exceptions and set `FAILED` status.
- [x] **Task 4: Testing (AC: 1-5)**
  - [x] Create integration tests in `backend/tests/test_analysis_integration.py`.
  - [x] Verify successful analysis flow with a mock transcript and mock agent response.
  - [x] Verify error handling scenarios.

## Dev Notes

-   **Integration Strategy:** Reuse `projeto_cortes` agents. Ensure the `crewai` dependency is available in the backend environment.
-   **Output Format:** The agents likely output JSON or a structured string. This needs to be reliably parsed into a list of `(start, end)` tuples or objects.
-   **Model Dependency:** CrewAI uses LLMs (Gemini/OpenAI). Ensure API keys are available in the environment (`.env`).
-   **Performance:** Agent execution can take time. Ensure the async loop is not blocked (run in threadpool or separate process if needed, though `subprocess` was avoided in favor of direct import, check if `crew.kickoff()` is async or blocking).

### Project Structure Notes

-   `backend/services/analysis.py`: New service wrapper.
-   `backend/orchestrator.py`: Update to include the new step.
-   `backend/models/schemas.py`: Update JobStatus.

### References

-   [Source: docs/epics.md#Story-3.1-CrewAI-Agent-Integration]
-   [Source: docs/architecture.md#Integration-Points]
-   [Source: docs/PRD.md#Video-Processing-Pipeline]

## Dev Agent Record

### Context Reference

- [Story Context](3-1-crewai-agent-integration.context.xml)

### Agent Model Used

Gemini 2.0 Flash

### Debug Log References

### Completion Notes List

- Successfully implemented `AnalysisService` wrapping `ViralCutsCrew`.
- Updated `JobStatus` and `Job` model to support analysis phase.
- Integrated analysis step into `JobOrchestrator`.
- Added comprehensive integration tests mocking the CrewAI execution.

### File List

- backend/services/analysis.py (NEW)
- backend/models/schemas.py (MODIFIED)
- backend/orchestrator.py (MODIFIED)
- backend/tests/test_analysis_integration.py (NEW)

## Dev Notes

### Learnings from Previous Story

**From Story 2-2-whisperx-transcription-integration (Status: review)**

-   **New Service Created**: `TranscriptionService` in `backend/services/transcription.py` - follow this pattern for `AnalysisService`.
-   **Integration Strategy**: Use `sys.path` modification to import `projeto_cortes` modules directly.
-   **State Management**: `JobStatus` enum needs to be extended (`ANALYZING`, `ANALYZED`).
-   **Testing**: Follow the integration test pattern established in `backend/tests/test_transcription_integration.py`.
-   **Advisory**: Monitor `sys.path` modification fragility.

[Source: docs/sprint-artifacts/2-2-whisperx-transcription-integration.md#Dev-Agent-Record]

## Senior Developer Review (AI)

### Reviewer: Amelia (AI)
### Date: 2025-12-05
### Outcome: Approve

**Summary:**
The implementation successfully integrates the CrewAI agents into the backend pipeline. The `AnalysisService` correctly wraps the `ViralCutsCrew`, handles input/output parsing, and is properly integrated into the `JobOrchestrator` with appropriate state management and error handling. Comprehensive integration tests are provided.

### Key Findings

-   **High Severity:** None.
-   **Medium Severity:** None.
-   **Low Severity:** None.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :-- | :--- | :--- | :--- |
| 1 | Agent Execution | IMPLEMENTED | `backend/services/analysis.py:53-60` |
| 2 | Viral Segment Selection | IMPLEMENTED | `backend/services/analysis.py:74-101` |
| 3 | State Transitions | IMPLEMENTED | `backend/orchestrator.py:100,125`, `backend/models/schemas.py:66-67` |
| 4 | Log Capture | IMPLEMENTED | `backend/services/analysis.py:52,67,71` |
| 5 | Error Handling | IMPLEMENTED | `backend/orchestrator.py:130-132`, `backend/services/analysis.py:70-72` |

**Summary:** 5 of 5 acceptance criteria fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :--- | :--- | :--- | :--- |
| Task 1: Implement Analysis Logic | [x] | VERIFIED COMPLETE | `backend/services/analysis.py` created |
| Task 2: Update Job State Machine | [x] | VERIFIED COMPLETE | `backend/models/schemas.py` updated |
| Task 3: Integrate into Orchestrator | [x] | VERIFIED COMPLETE | `backend/orchestrator.py` updated |
| Task 4: Testing | [x] | VERIFIED COMPLETE | `backend/tests/test_analysis_integration.py` created |

**Summary:** 4 of 4 completed tasks verified.

### Test Coverage and Gaps

-   **Coverage:** Integration tests in `backend/tests/test_analysis_integration.py` cover service initialization, successful analysis, failure scenarios, and orchestrator integration.
-   **Gaps:** None identified for this scope.

### Architectural Alignment

-   Follows the Modular Monolith pattern by treating `projeto_cortes` as a sub-module.
-   Uses `sys.path` modification as per established pattern (ADR-001).
-   Centralized orchestration in `JobOrchestrator`.

### Security Notes

-   Input to CrewAI is sanitized (transcript text).
-   Output parsing is robust against malformed JSON.

### Action Items

**Code Changes Required:**
- None.

**Advisory Notes:**
- Note: Ensure `GOOGLE_API_KEY` is set in the production environment for CrewAI to function.

