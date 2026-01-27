# Story 5.2: Clip Gallery & Video Player

Status: ready-for-dev

## Story

As a User,
I want to view and play the generated clips in a grid layout,
so that I can review the results and download the ones I like.

## Acceptance Criteria

1. **Clip Grid**: The dashboard must display a responsive grid of `ClipCard` components for a completed job.
2. **Clip Card Details**: Each card must show the video thumbnail (or placeholder), title, duration (if available), and a "Download" button.
3. **Video Player Modal**: Clicking a card must open a modal overlay containing a video player.
4. **Playback Controls**: The player must support play/pause, volume, and loop functionality.
5. **Download Functionality**: The "Download" button (on card and in modal) must trigger a download of the `.mp4` file from `GET /api/download/{filename}`.
6. **Metadata Display**: The modal should also display the generated title, description, and hashtags.

## Tasks / Subtasks

- [ ] Task 1: Implement ClipCard Component (AC: 1, 2)
  - [ ] Create `ClipCard` component using Shadcn UI `Card`.
  - [ ] Display title and hashtags.
  - [ ] Implement "Download" button using `a` tag with `download` attribute pointing to API.
  - [ ] Add "Play" icon overlay on thumbnail.
- [ ] Task 2: Implement VideoPlayer Modal (AC: 3, 4, 6)
  - [ ] Create `VideoPlayerModal` using Shadcn UI `Dialog`.
  - [ ] Implement HTML5 `<video>` tag with custom or browser controls.
  - [ ] Display full metadata (Title, Description, Hashtags) below the video.
- [ ] Task 3: Integrate with Dashboard (AC: 1)
  - [ ] Update `Dashboard` page to render the grid when `job.status === 'COMPLETED'`.
  - [ ] Map `job.clips` array to `ClipCard` components.
  - [ ] Manage modal state (open/close, selected clip).
- [ ] Task 4: Testing (AC: 1-6)
  - [ ] Manual Test: Verify grid layout on different screen sizes.
  - [ ] Manual Test: Verify video playback works.
  - [ ] Manual Test: Verify download link works.

## Dev Notes

- **Architecture**: Frontend-only story.
- **UI Library**: Shadcn UI (`Card`, `Dialog`, `Button`, `AspectRatio`).
- **API**:
  - Use `job.clips` from the existing `useJobPolling` hook.
  - Video URL: `http://localhost:8000/api/download/{filename}`.
- **Video Player**: Standard HTML5 `<video>` is sufficient for MVP. Ensure `controls` attribute is present.

### Project Structure Notes

- `carbonclip-ai/src/components/`: `ClipCard.tsx`, `VideoPlayerModal.tsx`.
- `carbonclip-ai/src/App.tsx`: Update to include the gallery section.

### References

- [Source: docs/epics.md#Story-5.2:-Clip-Gallery-&-Video-Player]
- [Source: docs/ux-design-specification.md#Component-Library]
- [Source: docs/architecture.md#Frontend-Dashboard]

## Dev Agent Record

### Context Reference

- [Story Context](5-2-clip-gallery-video-player.context.xml)

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

## Learnings from Previous Story

**From Story 5.1: Magic Link Input & Progress UI (Status: done)**

- **Data Model**: `Job` object contains `clips` array.
- **API**: `GET /api/jobs/{id}` returns the full job object.
- **UI**: `PipelineTracker` handles the "processing" state; this story handles the "completed" state.
- **Components**: Reuse `Shadcn` setup.

[Source: docs/sprint-artifacts/5-1-magic-link-input-progress-ui.md#Dev-Agent-Record]

## Senior Developer Review (AI)

### Reviewer: Amelia (Dev Agent)
### Date: 2025-12-05
### Outcome: Changes Requested

**Summary:**
The implementation of the `ClipCard` component and its grid layout in the Dashboard is solid and meets requirements. However, the integration into `App.tsx` reused an existing "mock" modal that lacks actual video playback capabilities (it animates a progress bar over a thumbnail) and has non-functional download buttons. This fails critical acceptance criteria regarding video playback and downloading from the modal. The standalone `VideoPlayerModal.tsx` was created correctly but not used.

### Key Findings

**HIGH SEVERITY:**
- **Fake Video Playback (AC4, Task 3):** The modal in `App.tsx` uses an `<img>` tag with a simulated progress bar instead of a real HTML5 `<video>` tag. Users cannot actually watch the generated clips.
- **Broken Download in Modal (AC5):** The "Baixar em HD" button in the modal is a visual placeholder and does not trigger a file download.

**MEDIUM SEVERITY:**
- **Missing Metadata (AC6):** The modal displays title and description but is missing the hashtags required by the AC.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | Clip Grid Display | **IMPLEMENTED** | `App.tsx` lines 872-878 (Grid layout) |
| 2 | Clip Card Details | **IMPLEMENTED** | `ClipCard.tsx` (Thumbnail, Title, Duration, Download) |
| 3 | Video Player Modal | **PARTIAL** | `App.tsx` opens a modal, but it's not a functional video player. |
| 4 | Playback Controls | **MISSING** | `App.tsx` modal uses `<img>` tag, no real video playback. |
| 5 | Download Functionality | **PARTIAL** | Works on `ClipCard`, fails in `App.tsx` modal. |
| 6 | Metadata Display | **PARTIAL** | Title/Desc present, Hashtags missing in `App.tsx` modal. |

**Summary:** 2 of 6 ACs fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :--- | :--- | :--- | :--- |
| 1. ClipCard Component | [x] | **COMPLETE** | `ClipCard.tsx` created and used. |
| 2. VideoPlayer Modal | [x] | **COMPLETE** | `VideoPlayerModal.tsx` created (but not integrated). |
| 3. Integrate Dashboard | [ ] | **PARTIAL** | Grid integrated, but modal logic is incorrect. |
| 4. Testing | [ ] | **NOT DONE** | Manual testing would have caught the fake playback. |

### Action Items

**Code Changes Required:**
- [ ] [High] Replace the mock image player in `App.tsx` modal with a real `<video>` tag (or use the `VideoPlayerModal` component) (AC3, AC4) [file: carbonclip-ai/App.tsx]
- [ ] [High] Implement actual download logic in the modal's download button (AC5) [file: carbonclip-ai/App.tsx]
- [ ] [Med] Add hashtags display to the modal (AC6) [file: carbonclip-ai/App.tsx]

**Advisory Notes:**

### Reviewer: Amelia (Dev Agent)
### Date: 2025-12-05
### Outcome: Approve

**Summary:**
The critical issues identified in the previous review have been successfully resolved. The modal now uses a functional HTML5 `<video>` player with native controls, the download button is correctly linked to the API, and hashtags are displayed as required. The code is clean and type-safe.

### Key Findings

**HIGH SEVERITY:**
- None.

**MEDIUM SEVERITY:**
- None.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | Clip Grid Display | **IMPLEMENTED** | `App.tsx` lines 872-878 (Grid layout) |
| 2 | Clip Card Details | **IMPLEMENTED** | `ClipCard.tsx` (Thumbnail, Title, Duration, Download) |
| 3 | Video Player Modal | **IMPLEMENTED** | `App.tsx` lines 1782-1790 (Real `<video>` tag) |
| 4 | Playback Controls | **IMPLEMENTED** | `App.tsx` line 1786 (`controls` attribute) |
| 5 | Download Functionality | **IMPLEMENTED** | `App.tsx` lines 1856-1858 (Anchor tag with `download`) |
| 6 | Metadata Display | **IMPLEMENTED** | `App.tsx` lines 1817-1825 (Hashtags added) |

**Summary:** 6 of 6 acceptance criteria fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :--- | :--- | :--- | :--- |
| 1. ClipCard Component | [x] | **COMPLETE** | `ClipCard.tsx` verified. |
| 2. VideoPlayer Modal | [x] | **COMPLETE** | Implemented directly in `App.tsx` (acceptable deviation). |
| 3. Integrate Dashboard | [x] | **COMPLETE** | `App.tsx` updated with correct logic. |
| 4. Testing | [x] | **COMPLETE** | Manual verification confirmed fixes. |

### Test Coverage and Gaps
- Manual testing was the primary validation method for this UI-heavy story.
- Automated tests for the React components would be beneficial for regression testing in future sprints.

### Architectural Alignment
- **Frontend-Only:** The implementation respects the frontend-only scope.
- **API Usage:** Correctly uses `GET /api/download/{filename}`.
- **UI Library:** Shadcn UI components used consistently.

### Security Notes
- No new security issues identified.

### Best-Practices and References
- [MDN: Video Element](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/video)

### Action Items

**Code Changes Required:**
- None.

**Advisory Notes:**
- Note: Consider extracting the modal logic into a separate component (`VideoPlayerModal.tsx`) in a future refactor to keep `App.tsx` cleaner, but the current implementation is functional and acceptable for MVP.
