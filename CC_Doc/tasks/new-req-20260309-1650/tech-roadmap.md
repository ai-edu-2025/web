# Technical Roadmap — Adaptive Quiz Sessions

## ADR-001: Session state is ephemeral client-side
Decision: Session lives in React state only. No server-side session model.
Rationale: Phase 1 has no auth; server sessions require user identity persistence.
Revisit: Phase 2 with JWT auth.

## ADR-002: Adaptive selection via server-side weighted sampling
Decision: Backend computes tag weights from Submission history; client receives ordered list.
Rationale: Keeps client dumb; server owns the learning model; easier to tune weights.

## Phase 1 of Sprint 2 — Foundation
- #27: tags migration + seed
- #28: session endpoint (adaptive sampling)
- #29: coach endpoint

## Phase 2 of Sprint 2 — Frontend
- #30: QuizSession + localStorage + session page
- #31: SessionHeader + SessionSummary + AICoach panel
- #32: Start Session button

## Phase 3 of Sprint 2 — QA
- #33: adaptive weighting tests + coach tests
