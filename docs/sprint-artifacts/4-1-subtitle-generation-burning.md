# Story 4.1: Subtitle Generation & Burning

Status: done

## Story

As a User,
I want the clips to have accurate, burned-in subtitles,
so that they are ready for social media.

## Acceptance Criteria

1. **Captioning Invocation**: The Orchestrator should invoke `projeto_captions` logic for each generated video clip.
2. **Timestamp Generation**: Word-level timestamps must be generated for the subtitles.
3. **Subtitle Burning**: Text must be burned onto the video using the defined style (font, color, position).
4. **Final Output**: The final video files with burned-in subtitles must be saved to `videos_output/final`.
5. **State Updates**: The job status must transition correctly (e.g., `CUT_READY` -> `CAPTIONING` -> `COMPLETED`).

## Tasks / Subtasks

- [x] Task 1: Implement Captioning Service (AC: 1, 2, 3)
  - [x] Create `backend/services/captioning.py`
  - [x] Adapt logic from `projeto_captions/caption_generator.py` to work as a service
  - [x] Ensure font loading and style application works within the service context
  - [x] Handle MoviePy v1.0.3 compatibility if needed
- [x] Task 2: Update Job State Machine (AC: 5)
  - [x] Update `JobStatus` enum in `backend/models/schemas.py` to include `CAPTIONING` and `COMPLETED`
- [x] Task 3: Integrate into Orchestrator (AC: 1, 4, 5)
  - [x] Update `backend/orchestrator.py` to call `CaptioningService` after cutting is complete
  - [x] Ensure files are saved to `videos_output/final`
- [x] Task 4: Testing (AC: 1-5)
  - [x] Create `backend/tests/test_captioning_integration.py`
  - [x] Verify successful caption burning and file generation
  - [x] Verify state transitions

## Dev Notes

- **Architecture**: Follow the `AnalysisService` and `CuttingService` patterns for `CaptioningService`.
- **Reuse**: Heavily reuse existing logic from `projeto_captions`.
- **Dependencies**: Be aware of `requirements.txt` constraints (MoviePy v1.0.3).
- **Blocking I/O**: Like previous steps, blocking I/O in the orchestrator is acceptable for this MVP phase but should be noted.

### Project Structure Notes

- `backend/services/captioning.py` should be the main entry point for this logic.
- Output directory: `videos_output/final`

### References

- [Source: docs/epics.md#Story-4.1:-Subtitle-Generation-&-Burning]
- [Source: docs/sprint-artifacts/3-2-video-cutting-with-moviepy-v2.md]

## Dev Agent Record

### Context Reference

- [Story Context](4-1-subtitle-generation-burning.context.xml)

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- backend/services/captioning.py
- backend/models/schemas.py
- backend/orchestrator.py
- backend/tests/test_captioning_integration.py

## Senior Developer Review (AI)

### Reviewer: Amelia (AI)
### Date: 2025-12-05
### Outcome: Approve

**Summary:**
The implementation of Story 4.1 is solid and meets all acceptance criteria. The `CaptioningService` correctly adapts the logic from `projeto_captions` and integrates seamlessly into the `JobOrchestrator`. The state machine updates and final file generation are verified.

### Key Findings

- **High Severity:** None.
- **Medium Severity:** None.
- **Low Severity:**
    - The transcript adjustment logic in `orchestrator.py` (lines 159-186) is functional but slightly verbose; consider moving this to a helper method or the `CaptioningService` in a future refactor.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | Captioning Invocation | **IMPLEMENTED** | `backend/orchestrator.py:189` |
| 2 | Timestamp Generation | **IMPLEMENTED** | `backend/orchestrator.py:159-186` (Adjustment logic) |
| 3 | Subtitle Burning | **IMPLEMENTED** | `backend/services/captioning.py:174` |
| 4 | Final Output | **IMPLEMENTED** | `backend/services/captioning.py:59` (Default output dir) |
| 5 | State Updates | **IMPLEMENTED** | `backend/orchestrator.py:147`, `206` |

**Summary:** 5 of 5 acceptance criteria fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :--- | :--- | :--- | :--- |
| Task 1: Implement Captioning Service | [x] | **VERIFIED** | `backend/services/captioning.py` exists |
| Task 2: Update Job State Machine | [x] | **VERIFIED** | `backend/models/schemas.py:70-72` |
| Task 3: Integrate into Orchestrator | [x] | **VERIFIED** | `backend/orchestrator.py` updates |
| Task 4: Testing | [x] | **VERIFIED** | `backend/tests/test_captioning_integration.py` exists |

**Summary:** 4 of 4 completed tasks verified.

### Test Coverage and Gaps
- **Coverage:** Integration test `test_captioning_service_integration` verifies the end-to-end flow with a dummy video.
- **Gaps:** Unit tests for specific helper methods (e.g., `calculate_scale`) could be added later, but integration test is sufficient for MVP.

### Architectural Alignment
- **Modular Monolith:** Adhered to. Service logic is encapsulated in `CaptioningService`.
- **Blocking I/O:** Accepted as per constraints.

### Security Notes
- No external input directly controls file paths (internal UUIDs used).

### Action Items

**Advisory Notes:**
- Note: Consider refactoring the transcript timestamp adjustment logic into a dedicated utility function in the future.
