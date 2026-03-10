# Sprint Plan — AI-Generated Unlimited Adaptive Quiz
**Date**: 2026-03-09
**Milestone**: Sprint 2: AI Generation

## Goal
Users can practice indefinitely — DB questions warm up the session, Claude generates fresh adaptive batches in the background, session never ends unless the user chooses to finish.

## Issue Breakdown

| # | Issue Title | Role | Effort | Depends |
|---|---|---|---|---|
| #34 | [BE] Session store + POST /generate/session/start | ⚙️ BE | M | none |
| #35 | [BE] Background batch generation + GET /next + POST /submit | ⚙️ BE | L | #34 |
| #36 | [FE] QuizSession infinite mode — batch trigger + pending UI | 🎨 FE | M | #35 |
| #37 | [QA] Tests — session store, batch generation, ephemeral grading | 🧪 QA | M | #35 |

## Execution Order
#34 → #35 → (#36 ‖ #37)

## Milestone
GitHub milestone: "Sprint 2: AI Generation" (milestone #4)
Issues created: #34, #35, #36, #37
