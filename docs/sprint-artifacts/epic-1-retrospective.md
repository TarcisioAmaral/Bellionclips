# Retrospective: Epic 1 - Foundation & Orchestration Core

**Date:** 2025-12-05
**Facilitator:** Bob (Scrum Master)
**Participants:** Alice (PO), Charlie (Dev), Dana (QA), TarcísioAmaral (Project Lead)

## Epic Overview
**Goal:** Establish the technical foundation (Modular Monolith) and the central Orchestrator service.
**Status:** COMPLETED
**Stories:**
- 1.1 Project Initialization & Repo Structure (DONE)
- 1.2 FastAPI Orchestrator Skeleton (DONE)
- 1.3 Frontend-Backend Connection (DONE)

## What Went Well (Successes)
- **Repo Restructuring:** Clean separation of concerns achieved while preserving legacy engines (`projeto_cortes`, `projeto_captions`).
- **Foundation:** FastAPI backend and React frontend successfully connected.
- **Delivery:** All 3 planned stories were delivered.

## Challenges & Lessons Learned
- **Port Conflicts:** Port 8000 was occupied, forcing a switch to 8002.
    - *Lesson:* Dynamic port configuration is essential. Hardcoding ports is risky.
- **Technical Debt:** FastAPI `on_event` deprecation warning flagged.
    - *Lesson:* Need to plan for `lifespan` refactoring in future maintenance.

## Action Items
- [ ] **Standardize Port Usage:** Document Port 8002 as the default backend port or implement dynamic config loading. (Owner: Charlie)
- [ ] **Refactor Startup Events:** Schedule a tech-debt task to replace `on_event` with `lifespan` handler. (Owner: Charlie)

## Conclusion
Epic 1 is **VERIFIED DONE**. The system foundation is stable and ready for Epic 2 (Video Ingestion).
