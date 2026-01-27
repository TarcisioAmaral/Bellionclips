# Story 1.2: FastAPI Orchestrator Skeleton

Status: review

## Story

**As a** Developer,
**I want** to create the basic FastAPI application with a Job Manager,
**So that** we can track the state of video processing tasks.

## Acceptance Criteria

1.  **Job Model:** Implement `Job` model as defined in `architecture.md` (Pydantic).
2.  **Entry Point:** Implement `main.py` entry point.
3.  **Job Manager:** Implement `orchestrator.py` with `JobManager` class (in-memory storage).
4.  **Server Startup:** Start server on port 8000 (or 8002 if 8000 taken).
5.  **Create Job Endpoint:** Endpoint `POST /api/jobs` creates a job and returns ID + status.
6.  **Get Job Endpoint:** Endpoint `GET /api/jobs/{id}` returns job details.

## Tasks / Subtasks

- [x] **Task 1: Define Data Models (AC: 1)**
    - [x] Create `backend/models.py`.
    - [x] Define `JobStatus` enum (QUEUED, PROCESSING, COMPLETED, FAILED).
    - [x] Define `Job` Pydantic model.
- [x] **Task 2: Implement Job Manager (AC: 3)**
    - [x] Create `backend/orchestrator.py`.
    - [x] Implement `JobManager` class.
    - [x] Implement `create_job` method.
    - [x] Implement `get_job` method.
- [x] **Task 3: Create API Endpoints (AC: 2, 5, 6)**
    - [x] Update `backend/main.py`.
    - [x] Initialize `FastAPI` app.
    - [x] Initialize `JobManager` instance.
    - [x] Add `POST /api/jobs` route.
    - [x] Add `GET /api/jobs/{id}` route.
    - [x] Configure CORS for frontend access.
- [x] **Task 4: Verify Server (AC: 4)**
    - [x] Run server using `uvicorn`.
    - [x] Verify startup on port 8000 (or 8002).
    - [x] Test endpoints using curl or Postman.

## Dev Notes

### Architecture Patterns and Constraints
-   **Orchestration Pattern:** Centralized Controller. `OrchestratorService` manages state.
-   **State Management:** In-Memory + File System (MVP).
-   **Error Handling:** Global exception handler in FastAPI.
-   **Naming Conventions:** `snake_case` for Python, `kebab-case` for URLs.

### Project Structure Notes
-   `backend/main.py` is the entry point.
-   `backend/orchestrator.py` contains core logic.
-   `backend/models.py` contains Pydantic models.

### Learnings from Previous Story

**From Story 1.1 (Status: done)**

-   **Port Configuration:** Backend runs on port 8002 because 8000 was occupied. Be prepared to use 8002 or configure port dynamically.
-   **Entry Point:** `server.py` was renamed to `main.py`. Ensure we continue using `main.py`.
-   **Frontend:** Frontend runs on port 3000. Ensure CORS allows this origin.
-   **Structure:** `backend/` directory exists and has `requirements.txt`.

[Source: stories/1-1-project-initialization-repo-structure.md#Dev-Agent-Record]

### References

-   [Source: docs/epics.md#Story-1.2-FastAPI-Orchestrator-Skeleton]
-   [Source: docs/architecture.md#Data-Architecture]
-   [Source: docs/architecture.md#API-Contracts]

## Dev Agent Record

### Context Reference

- [Story Context](1-2-fastapi-orchestrator-skeleton.context.xml)

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- backend/main.py
- backend/orchestrator.py
- backend/models/schemas.py
- backend/models/__init__.py
- backend/verify_api.py

## Senior Developer Review (AI)

- **Reviewer:** Dev Agent (Amelia)
- **Date:** 2025-12-04
- **Outcome:** **APPROVE**

### Summary

The implementation successfully establishes the FastAPI orchestrator skeleton. The Job Manager, Data Models, and API endpoints are correctly implemented and verified. The code structure is clean and follows the architecture guidelines.

### Key Findings

- **[Low] Deprecated Event Handlers:** `app.on_event("startup")` and `shutdown` are deprecated in recent FastAPI versions. Consider migrating to the `lifespan` context manager in a future refactor.
- **[Note] Model Structure:** Data models were correctly consolidated into `backend/models/schemas.py` to resolve module conflicts.

### Acceptance Criteria Coverage

| AC# | Description | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | **Job Model** (Pydantic) | **IMPLEMENTED** | `backend/models/schemas.py`: `Job`, `JobStatus` classes. |
| 2 | **Entry Point** (main.py) | **IMPLEMENTED** | `backend/main.py`: `app = FastAPI(...)`. |
| 3 | **Job Manager** (In-Memory) | **IMPLEMENTED** | `backend/orchestrator.py`: `JobManager` class with dict storage. |
| 4 | **Server Startup** | **IMPLEMENTED** | `backend/main.py`: `uvicorn.run` on port 8000/8002. |
| 5 | **Create Job Endpoint** | **IMPLEMENTED** | `backend/main.py`: `POST /api/jobs`. |
| 6 | **Get Job Endpoint** | **IMPLEMENTED** | `backend/main.py`: `GET /api/jobs/{id}`. |

**Summary:** 6 of 6 acceptance criteria fully implemented.

### Task Completion Validation

| Task | Marked As | Verified As | Evidence |
| :--- | :--- | :--- | :--- |
| 1. Define Data Models | [x] | **VERIFIED** | `backend/models/schemas.py` exists. |
| 2. Implement Job Manager | [x] | **VERIFIED** | `backend/orchestrator.py` exists. |
| 3. Create API Endpoints | [x] | **VERIFIED** | `backend/main.py` has routes. |
| 4. Verify Server | [x] | **VERIFIED** | `backend/verify_api.py` created and passed. |

**Summary:** 4 of 4 completed tasks verified.

### Action Items

**Advisory Notes:**
- Note: Migrate from `on_event` to `lifespan` for FastAPI startup/shutdown logic in the future.
- Note: Ensure `backend/models` package structure is maintained as the project grows.

