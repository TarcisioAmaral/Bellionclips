# Retrospective - Epic 4: Captioning & Final Export

**Date:** 2025-12-05
**Facilitator:** Bob (Scrum Master)
**Participants:** Alice (PO), Charlie (Senior Dev), Dana (QA), Elena (Junior Dev), TarcísioAmaral (Project Lead)

---

## 1. Epic Summary

**Goal:** Integrate the captioning engine (`projeto_captions`) and viral metadata generation to produce final, social-media-ready video clips.

-   **Status:** ✅ Completed
-   **Stories Delivered:**
    -   Story 4.1: Subtitle Generation & Burning
    -   Story 4.2: Metadata Generation (Title/Desc)
-   **Completion Rate:** 100% (2/2 stories)

## 2. What Went Well (Successes)

-   **Seamless Integration:** The integration of `SeoCrew` for metadata and `CaptioningService` for subtitles went smoothly, validating the modular approach.
-   **Frontend Readiness:** The `carbonclip-ai` frontend was pre-designed with this workflow in mind, reducing the risk for the upcoming Epic 5.
-   **Value Delivery:** The system now produces fully finished assets (video + metadata) ready for posting.

## 3. Challenges & Learnings

-   **Orchestrator Complexity:** The `JobOrchestrator` is handling increasing responsibilities (state, paths, service orchestration). While not a blocker, it is a "Watch Item" for future refactoring.
-   **Transcript Adjustment:** The logic for adjusting timestamps in the orchestrator is verbose.
    -   *Learning:* Keep an eye on "fat" classes. If `JobOrchestrator` grows significantly in Epic 5, we will refactor.

## 4. Key Decisions

-   **Accept Complexity:** We accepted the current complexity of the Orchestrator to avoid premature optimization, knowing it will naturally grow.
-   **Focus on Integration:** For Epic 5, the focus is strictly on integrating the existing frontend blocks with the backend, "not reinventing the wheel."

## 5. Action Items & Next Steps

### For Epic 5 Preparation (Unified Dashboard)

| Action Item | Owner | Priority | Notes |
| :--- | :--- | :--- | :--- |
| **Verify API Contracts** | Senior Dev | High | Ensure `GET /api/jobs/{id}` returns data exactly as the `PipelineTracker` component expects it. |
| **Validate Polling** | QA | Medium | Verify that simple polling (e.g., every 2s) is sufficient and doesn't overload the local server. |
| **Magic Link Validation** | Dev | Medium | Confirm backend validation for YouTube URLs matches frontend validation. |

## 6. Readiness for Next Epic

The team is **READY** to proceed to **Epic 5**.

-   **Dependencies:** Backend is fully functional. Frontend is designed.
-   **Risks:** Minor risk of API/Frontend data mismatch.
-   **Focus:** Polish, Integration, and "Cyber-Professional" Aesthetics.
