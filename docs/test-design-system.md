# System-Level Test Design

**Date:** 2025-12-03
**Author:** Murat (TEA Agent)
**Status:** Draft

## Testability Assessment

### Controllability: PASS
-   **API-Driven:** The core logic is exposed via FastAPI endpoints (`POST /api/jobs`), allowing easy triggering of workflows.
-   **Modular Engines:** `projeto_cortes` and `projeto_captions` are separate modules. We can mock their entry points in the Orchestrator to test the state machine without running heavy AI models.
-   **State Management:** In-memory job store is simple to inspect and reset for MVP.

### Observability: PASS
-   **Job Status API:** `GET /api/jobs/{id}` provides real-time visibility into the pipeline state.
-   **Logging:** Architecture mandates centralized logging (`backend/logs/app.log`), which is critical for debugging subprocesses.
-   **FileSystem Outputs:** Intermediate files (`videos_output/raw`, `clips`, `final`) are predictable and verifiable.

### Reliability: CONCERNS
-   **Subprocess Dependency:** Calling Python scripts via `subprocess` or direct import can be flaky if environments mismatch.
    -   *Mitigation:* Use shared virtual environment or explicit path configuration.
-   **Long-Running Processes:** Video processing is slow. Tests involving real processing will be slow and prone to timeouts.
    -   *Mitigation:* Heavy reliance on mocking for CI/CD. Real E2E tests should be limited and run on a schedule.

## Architecturally Significant Requirements (ASRs)

| ASR ID | Requirement | Risk Score | Test Strategy |
| :--- | :--- | :--- | :--- |
| ASR-01 | **NFR1: Support 1-hour videos** | 9 (High) | **Performance Test:** Manually test with a 1-hour video on the target hardware to baseline processing time and resource usage. |
| ASR-02 | **NFR3: Job Queueing** | 6 (High) | **Integration Test:** Submit 5 concurrent jobs and verify they are processed sequentially (or queued) without crashing the server. |
| ASR-03 | **NFR4: Minimal Intrusion** | 4 (Med) | **Code Review / Static Analysis:** Ensure no core logic in `projeto_cortes` is modified. Integration tests should treat it as a black box. |

## Test Levels Strategy

### Unit Tests (20%)
-   **Focus:** Orchestrator state machine transitions, Pydantic model validation, utility functions (file path handling).
-   **Tool:** `pytest`

### Integration Tests (60%)
-   **Focus:** FastAPI endpoints, interaction between Orchestrator and "Mocked" Engines.
-   **Strategy:** Mock the actual `crewai` and `whisperx` calls. Verify that the Orchestrator correctly calls the mocks and updates job status.
-   **Tool:** `pytest` + `TestClient`

### E2E Tests (20%)
-   **Focus:** Full "Happy Path" from React Frontend -> Backend -> Real Engines -> Output File.
-   **Strategy:** Run 1-2 full cycles with a short (1 min) video to verify the entire pipeline integration.
-   **Tool:** Manual Verification (MVP) / Playwright (Future)

## NFR Testing Approach

-   **Performance (NFR1, NFR2):**
    -   Measure "Time to First Response" for API calls.
    -   Measure total processing time for benchmark videos (5min, 15min, 60min).
-   **Reliability (NFR3):**
    -   "Chaos Monkey" style testing: Kill the backend during a job and verify state recovery (or clean failure).
    -   Test invalid YouTube URLs and private videos.
-   **Maintainability (NFR4, NFR5):**
    -   Strict separation of concerns. Tests should fail if the Orchestrator tries to import internal logic from engines instead of public interfaces.

## Test Environment Requirements

-   **GPU Access:** Real E2E tests require a machine with a GPU (CUDA) for WhisperX.
-   **Disk Space:** Significant space needed for temp video files during testing.
-   **Cleanup:** Test runner must aggressively clean up `videos_output` to prevent disk fill-up.

## Recommendations for Implementation

1.  **Mocking Library:** Use `unittest.mock` or `pytest-mock` to stub out the heavy AI calls in the backend tests.
2.  **Sample Media:** Commit a small, royalty-free "Golden Video" (30s) to the repo for consistent E2E testing.
3.  **Timeout Configuration:** Configure generous timeouts for the Orchestrator's subprocess calls to handle large videos.
