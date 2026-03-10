"""Ephemeral in-process session store for AI-generated quiz sessions.

See ADR-003: sessions live in-process; lost on restart; no Redis for Phase 1.
Each session has its own asyncio.Lock to prevent concurrent mutation.
"""

from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass, field


@dataclass
class SessionState:
    topic: str
    # DB seed questions with full data (correct_answers included server-side)
    db_questions: list[dict] = field(default_factory=list)
    # AI-generated questions waiting to be served (correct_answer stripped before delivery)
    ai_queue: list[dict] = field(default_factory=list)
    # True while a background Claude batch job is in flight
    generating: bool = False
    # Prompts already shown — used for dedup
    used_prompts: set[str] = field(default_factory=set)
    # question_key → correct_answers (list[str]) — NEVER sent to client
    correct_answers_map: dict[str, list[str]] = field(default_factory=dict)
    # Per-session lock — prevents concurrent /next or /submit races
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


# Module-level singleton — see ADR-003
_sessions: dict[str, SessionState] = {}


def create_session(topic: str) -> tuple[str, SessionState]:
    """Create a new session, returning (session_id, state)."""
    session_id = str(uuid.uuid4())
    state = SessionState(topic=topic)
    _sessions[session_id] = state
    return session_id, state


def get_session(session_id: str) -> SessionState | None:
    return _sessions.get(session_id)


def delete_session(session_id: str) -> None:
    _sessions.pop(session_id, None)
