# Sprint Plan — Sprint 2: Adaptive Quiz Sessions

Goal: User starts a topic session, navigates questions with prev/next and live score,
gets adaptive question selection based on tag weakness, and can consult AI Coach
for a performance summary and study material recommendations.

## Issue Execution Order

#27 → #28 → #30 → #31
                 ↘ #32 (parallel with #31)
#27 → #29 → #33 (after #28, #29, #30)

## Issues

| # | Title | Role | Effort |
|---|-------|------|--------|
| #27 | [BE] Tags model + migration + seed | backend-dev | M |
| #28 | [BE] Adaptive session endpoint | backend-dev | L |
| #29 | [AI] Coach endpoint | ai-dev | M |
| #30 | [FE] QuizSession + localStorage + session page | frontend-dev | L |
| #31 | [FE] SessionHeader + SessionSummary + AICoach | frontend-dev | M |
| #32 | [FE] Start Session button | frontend-dev | S |
| #33 | [QA] Adaptive weighting + coach tests | qa-engineer | M |

Milestone: Phase 1 (no new milestone needed)
