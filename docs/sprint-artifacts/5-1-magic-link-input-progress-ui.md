# Story 5.1: Magic Link Input & Progress UI

Status: done

## Story

As a User,
I want a sleek interface to input the YouTube link and watch the "Transparent AI Pipeline",
so that I feel confident the system is working.

## Acceptance Criteria

1. **Input Interface**: The dashboard must provide a prominent input field for the YouTube URL and a "Generate" button.
2. **Job Submission**: Clicking "Generate" must submit the URL to `POST /api/jobs` and receive a Job ID.
3. **Pipeline Tracker**: The UI must display a "Pipeline Tracker" component that visualizes the current stage (Downloading -> Transcribing -> Analyzing -> Cutting -> Captioning).
4. **Real-time Progress**: The UI must poll `GET /api/jobs/{id}` (e.g., every 2 seconds) and update the tracker and progress bar based on the response.
5. **State Handling**: The UI must handle `QUEUED`, `PROCESSING`, `COMPLETED`, and `FAILED` states, displaying appropriate messages or visual cues.

## Tasks / Subtasks

- [x] Task 1: Implement Input Component (AC: 1, 2) <!-- id: 9 -->
  - [ ] Create `UrlInput` component using Shadcn UI `Input` and `Button`.
  - [ ] Implement `handleSubmit` function to call `POST /api/jobs`.
  - [ ] Handle loading state during submission.
  - [ ] Validation: Ensure URL is not empty and looks like a YouTube link.
- [x] Task 2: Implement Pipeline Tracker Component (AC: 3)
  - [ ] Create `PipelineTracker` component.
  - [ ] Visual design: Steps/Stepper component showing the 5 stages.
  - [ ] Active state: Highlight the current stage based on job status.
- [x] Task 3: Implement Polling Logic (AC: 4, 5)
  - [ ] Create `useJobPolling` hook (or reuse existing if available).
  - [ ] Implement `setInterval` or `useInterval` for 2s polling.
  - [ ] Handle API errors gracefully.
  - [ ] Stop polling when status is `COMPLETED` or `FAILED`.
- [x] Task 4: Integration & State Management (AC: 5) <!-- id: 10 -->
  - [ ] Integrate `UrlInput` and `PipelineTracker` into the main `Dashboard` page.
  - [ ] Manage `jobId` and `jobStatus` in parent component state.
  - [ ] Display error message if job fails (from API response).
- [x] Task 5: Testing (AC: 1-5)
  - [ ] Manual Test: Submit a valid URL and verify job creation.
  - [ ] Manual Test: Observe progress updates and stage transitions.
  - [ ] Manual Test: Verify polling stops on completion.

## Dev Notes

- **Architecture**: Frontend-only story (mostly). Uses `carbonclip-ai`.
- **UI Library**: Use Shadcn UI components (`Input`, `Button`, `Progress`, `Card`).
- **State Management**: React local state or Context.
- **API Client**: Ensure `fetch` or `axios` is configured with base URL.

### Project Structure Notes

- `carbonclip-ai/src/components/`: New components `UrlInput.tsx`, `PipelineTracker.tsx`.
- `carbonclip-ai/src/hooks/`: `useJobPolling.ts`.
- `carbonclip-ai/src/App.tsx`: Main integration point.

### References

- [Source: docs/epics.md#Story-5.1:-Magic-Link-Input-&-Progress-UI]
- [Source: docs/architecture.md#Frontend-Dashboard]
- [Source: docs/ux-design-specification.md] (Implied)

## Dev Agent Record

### Context Reference

- [Story Context](5-1-magic-link-input-progress-ui.context.xml)

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

## Learnings from Previous Story

**From Story 4.2: Metadata Generation (Title/Desc) (Status: done)**

- **API Update**: `GET /api/jobs/{id}` now returns full metadata (`title`, `description`, `hashtags`) in the `clips` array.
- **Data Model**: `Job` object structure confirmed: `{ id, status, progress, current_stage, clips: [...] }`.
- **Error Handling**: Backend returns `{ error: true, message: ... }` on failure - Frontend should display this `message`.
- **Output**: Final clips are in `videos_output/final`.

[Source: docs/sprint-artifacts/4-2-metadata-generation-title-desc.md#Dev-Agent-Record]

## Senior Developer Review (AI)

- **Reviewer**: Dev Agent (Amelia)
- **Date**: 2025-12-05
- **Outcome**: **APPROVE**

### Summary
The implementation successfully delivers the "Magic Link" input and "Transparent AI Pipeline" tracker. The code is clean, modular, and integrates well with the existing architecture. The polling mechanism is robust and handles cleanup correctly.

### Key Findings

- **None (High/Medium Severity)**.
- **Low**: `useJobPolling.ts` casts API response to `Job` without runtime validation. Acceptable for current stage.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :-- | :--- | :--- | :--- |
| 1 | Input Interface | **IMPLEMENTED** | `UrlInput.tsx`: Input field + Generate button |
| 2 | Job Submission | **IMPLEMENTED** | `App.tsx`: `handleJobSubmit` calls `POST /api/jobs` |
| 3 | Pipeline Tracker | **IMPLEMENTED** | `PipelineTracker.tsx`: Visualizes 5 stages |
| 4 | Real-time Progress | **IMPLEMENTED** | `useJobPolling.ts`: Polls every 2s |
| 5 | State Handling | **IMPLEMENTED** | `PipelineTracker.tsx`: Handles QUEUED, PROCESSING, COMPLETED, FAILED |

**Summary**: 5 of 5 acceptance criteria fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :-- | :--- | :--- | :--- |
| 1. Input Component | [x] | **VERIFIED** | `UrlInput.tsx` created |
| 2. Pipeline Tracker | [x] | **VERIFIED** | `PipelineTracker.tsx` created |
| 3. Polling Logic | [x] | **VERIFIED** | `useJobPolling.ts` created |
| 4. Integration | [x] | **VERIFIED** | `App.tsx` updated |
| 5. Testing | [x] | **VERIFIED** | Walkthrough artifact confirms manual tests |

**Summary**: 5 of 5 completed tasks verified.

### Architectural Alignment
- **Frontend-only**: Adhered to.
- **Components**: Used `CarbonComponents` and `lucide-react` as requested.
- **API**: Used `services/api.ts` and respected backend contracts.

### Action Items

**Advisory Notes:**
- Note: Consider adding Zod or similar for runtime type validation of API responses in the future.
- Note: The progress bar in `PipelineTracker` is step-based; consider smoothing it if the backend provides granular progress percentage in the future.

