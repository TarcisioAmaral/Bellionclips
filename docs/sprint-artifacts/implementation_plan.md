# Implementation Plan - Story 5.2: Clip Gallery & Video Player

## Goal Description
Implement a responsive clip gallery in the dashboard to display generated video clips. Each clip will be shown as a card with a thumbnail, title, and duration. Clicking a card will open a video player modal with playback controls and metadata. Users can also download the clips.

## User Review Required
> [!NOTE]
> No breaking changes or critical design decisions requiring immediate user review. Standard feature implementation.

## Proposed Changes

### Frontend Components (`carbonclip-ai/src/components`)

#### [NEW] [ClipCard.tsx](file:///c:/Users/Oasis/Desktop/projetos/BELLION/OpusClip-COPY/pipes/carbonclip-ai/src/components/ClipCard.tsx)
- Create a new component `ClipCard` using Shadcn UI `Card`.
- Props: `clip: ViralClip`.
- Render:
  - Thumbnail (using `img` tag).
  - Play icon overlay.
  - Title and hashtags.
  - Download button (using `a` tag with `download` attribute pointing to `http://localhost:8000/api/download/{filename}`).
  - `onClick` handler to open the video player modal.

#### [NEW] [VideoPlayerModal.tsx](file:///c:/Users/Oasis/Desktop/projetos/BELLION/OpusClip-COPY/pipes/carbonclip-ai/src/components/VideoPlayerModal.tsx)
- Create a new component `VideoPlayerModal` using Shadcn UI `Dialog`.
- Props: `isOpen: boolean`, `onClose: () => void`, `clip: ViralClip | null`.
- Render:
  - HTML5 `<video>` tag with `controls`, `autoPlay`, and `loop`.
  - Source URL: `http://localhost:8000/api/download/{filename}`.
  - Metadata section below video: Title, Description, Hashtags.
  - Download button.

### Main Application (`carbonclip-ai/src/App.tsx`)

#### [MODIFY] [App.tsx](file:///c:/Users/Oasis/Desktop/projetos/BELLION/OpusClip-COPY/pipes/carbonclip-ai/src/App.tsx)
- Import `ClipCard` and `VideoPlayerModal`.
- In the `Dashboard` view (likely within the `home` tab or a conditional render based on `job.status`):
  - Check if `job.status === 'COMPLETED'`.
  - If completed, map `job.clips` to `ClipCard` components in a grid layout (using CSS grid or Flexbox).
  - Add state for `isModalOpen` and `selectedClip` (reuse or adapt existing `selectedClip` state if appropriate, noting that `App.tsx` already has some modal logic for `ViralClip` which might need refactoring or reusing).
  - Render `VideoPlayerModal` conditionally.

## Verification Plan

### Automated Tests
- None specified for this frontend-only story in the context.

### Manual Verification
1.  **Start Backend**: Ensure the FastAPI backend is running (`python server.py` or `python main.py` on port 8000).
2.  **Start Frontend**: Ensure the React app is running (`npm run dev`).
3.  **Simulate Completed Job**:
    - Since we might not have a full backend flow ready to complete a job in real-time without a long wait, we can temporarily mock the `useJobPolling` hook or the `job` state in `App.tsx` to return a `COMPLETED` job with mock clips.
    - Alternatively, submit a job if the backend is fully functional and wait for completion.
4.  **Verify Grid**: Check that clips appear in a grid layout.
5.  **Verify Playback**: Click a clip card and ensure the modal opens and video plays.
6.  **Verify Download**: Click the download button and ensure the browser initiates a file download from the correct API endpoint.
7.  **Verify Metadata**: Check that title, description, and hashtags are correct in the modal.
