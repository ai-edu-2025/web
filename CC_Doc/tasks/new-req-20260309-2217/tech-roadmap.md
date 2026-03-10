# Technical Roadmap — AI-Generated Unlimited Adaptive Quiz
**Date**: 2026-03-09

## Phase 1 — Foundation (Sprint 2, first)

Files to create/modify:
- `backend/session_store.py` (new) — SessionStore class, asyncio.Lock per session
- `backend/routers/generate.py` (new) — POST /start, POST /trigger-batch, GET /next, POST /submit
- `backend/schemas.py` (extend) — GeneratedQuestion, SessionStartRequest/Response, NextQuestionResponse
- `backend/main.py` (extend) — register generate router

Session store data shape:
```python
@dataclass
class SessionState:
    topic: str
    db_questions: list[dict]      # seed questions with correct_answers
    ai_queue: list[dict]          # generated questions waiting to be served
    generating: bool              # background task in flight
    used_prompts: set[str]        # dedup
    correct_answers_map: dict     # question_index → correct_answer(s)
    lock: asyncio.Lock
```

Claude prompt strategy:
- System: strict JSON array schema for 5 questions
- User: topic + tag_performance table (same format as coach endpoint)
- Difficulty calibration: accuracy ≥ 70% → hard, < 70% → easy/medium, unknown → medium
- max_tokens=2048, 5 questions per batch

## Phase 2 — Frontend (Sprint 2, after Phase 1)

Files to modify:
- `frontend/components/QuizSession.tsx` — extend state machine
- `frontend/lib/types.ts` (new) — shared API types

State machine additions:
- `sessionId: string | null`
- `aiPhase: boolean` — true once DB pool exhausted
- `pendingPoll: ReturnType<typeof setInterval> | null`
- Batch trigger: fire-and-forget after every 5th answered question
- Polling: 2s interval, max 15 attempts (30s timeout)

## ADR Required

### ADR-003: Ephemeral Session Store — In-Process Dict
**Decision**: Use a module-level Python dict (with per-session asyncio.Lock) for Phase 1.

**Rationale**:
- No new infrastructure (Redis) needed for single-instance deployment
- asyncio.Lock prevents race conditions within a single event loop
- Sessions are inherently short-lived (one practice session ≈ 20–60 min)
- Acceptable data loss on server restart (user just starts a new session)

**Trade-offs**:
- Lost on server restart ← acceptable for Phase 1
- Not horizontally scalable ← document Redis upgrade path for Phase 2

**Upgrade path**: Replace `session_store.py` singleton with a Redis-backed store using `aioredis`; no API contract changes needed.
