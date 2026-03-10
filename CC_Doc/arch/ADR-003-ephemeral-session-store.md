# ADR-003: Ephemeral Session Store — In-Process Dict

**Date**: 2026-03-09
**Status**: Accepted
**Deciders**: Architect

## Context
The AI-generated unlimited quiz feature requires a server-side store for ephemeral session state:
- Session ID → seed DB questions (with correct_answers)
- AI-generated question queue (correct_answers held server-side, never sent to client)
- Background generation status flag
- Used prompt dedup set

## Decision
Use a module-level Python dict in `backend/session_store.py` with a per-session `asyncio.Lock`.

```python
_sessions: dict[str, SessionState] = {}
```

## Rationale
- No new infrastructure required (no Redis, no Celery)
- FastAPI runs in a single asyncio event loop; asyncio.Lock is sufficient for concurrency safety within that loop
- Sessions are short-lived (one quiz session ≈ 20–60 min)
- Acceptable data loss: if server restarts, user sees a fresh session — no meaningful harm
- Ships faster: Redis integration would add ~1–2 days of setup + testing

## Trade-offs

| Concern | Impact | Mitigation |
|---|---|---|
| Lost on server restart | Session invalidated | User starts fresh session (low harm) |
| Not horizontally scalable | Can't run multiple instances | Single-instance deployment for Phase 1 |
| Memory growth | Stale sessions accumulate | Add TTL cleanup (30 min inactivity) in Phase 2 |

## Upgrade Path (Phase 2)
Replace `session_store.py` singleton with Redis-backed store using `aioredis`:
- Same `SessionStore` interface
- No API contract changes
- Enables multi-instance horizontal scaling
