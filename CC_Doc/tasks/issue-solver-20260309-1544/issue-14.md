# Issue #14: QuizPlayer component + quiz page route

**GitHub**: https://github.com/ai-edu-2025/web/issues/14
**Agent**: 🎨 Frontend Dev
**Status**: 🔄 in-progress
**Started**: 2026-03-09 15:44

---

## Problem Description

No interactive quiz UI exists. Users can browse topics but cannot take a quiz.
Need a QuizPlayer component and a /quiz/[topic]/[id] page route.

## 🧠 Solution Approach (思路)

### State machine (local useState)
```
loading → question loaded → answer selected → submitting → result shown
```

### API calls
- Mount: GET /quiz/{topic}/{id} → populate question
- Submit: POST /quiz/{topic}/{id}/submit → show ResultPanel

### Files
- `frontend/components/QuizPlayer.tsx` — "use client", all interaction logic
- `frontend/app/quiz/[topic]/[id]/page.tsx` — server component, passes params
- `frontend/app/topics/[topic]/page.tsx` — update to link quiz questions

### Key design decisions
- Single-choice: radio inputs; multi-choice: checkboxes
- Submit disabled until ≥1 answer selected
- On submit show ResultPanel (inline, not new page) with retry option that resets state
- NEXT_PUBLIC_API_URL for all fetch calls
- No timer in Phase 1 (issue mentions optional — skip for simplicity)

### Risks
- NEXT_PUBLIC_API_URL must be set in .env.local for local dev
- Topics page currently shows stub "No quizzes yet" — need to fetch question list

---

## Implementation Checklist
- [x] Approach documented
- [ ] QuizPlayer.tsx written
- [ ] quiz/[topic]/[id]/page.tsx written
- [ ] topics/[topic]/page.tsx updated
- [ ] Build passing
- [ ] Local commit
