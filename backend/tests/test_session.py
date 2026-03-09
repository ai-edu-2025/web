"""Adaptive session endpoint tests.

Covers: no-history uniform sampling, weak-tag boosting, pool-smaller-than-limit,
correct_answers never exposed, and user_id attribution.
"""

from __future__ import annotations

import uuid
from collections import Counter

import pytest
from sqlalchemy import insert

from models import Question, Submission

# ── Fixtures ─────────────────────────────────────────────────────────────────

Q_SEARCHING = {
    "id": uuid.uuid4(),
    "topic": "java",
    "subtopic": "collections",
    "difficulty": "easy",
    "type": "single_choice",
    "prompt": "HashMap get complexity?",
    "choices": [{"id": "a", "text": "O(1)"}, {"id": "b", "text": "O(n)"}],
    "correct_answers": ["a"],
    "explanation": "O(1) average.",
    "tags": ["collections", "complexity"],
}

Q_CONCURRENCY = {
    "id": uuid.uuid4(),
    "topic": "java",
    "subtopic": "concurrency",
    "difficulty": "medium",
    "type": "single_choice",
    "prompt": "volatile vs synchronized?",
    "choices": [{"id": "a", "text": "visibility only"}, {"id": "b", "text": "both"}],
    "correct_answers": ["b"],
    "explanation": "synchronized = visibility + atomicity.",
    "tags": ["concurrency", "threading"],
}

Q_OOP = {
    "id": uuid.uuid4(),
    "topic": "java",
    "subtopic": "oop",
    "difficulty": "medium",
    "type": "single_choice",
    "prompt": "interface vs abstract?",
    "choices": [{"id": "a", "text": "multiple"}, {"id": "b", "text": "single"}],
    "correct_answers": ["a"],
    "explanation": "Multiple interfaces allowed.",
    "tags": ["oop", "design"],
}

ALL_QUESTIONS = [Q_SEARCHING, Q_CONCURRENCY, Q_OOP]


@pytest.fixture(autouse=True)
async def seed(db_session):
    await db_session.execute(insert(Question).values(ALL_QUESTIONS))
    await db_session.commit()


# ── No-history case ───────────────────────────────────────────────────────────


async def test_session_no_user_id_returns_questions(client):
    resp = await client.get("/quiz/java/session")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert 1 <= len(data) <= 3


async def test_session_no_user_id_returns_up_to_limit(client):
    resp = await client.get("/quiz/java/session?limit=2")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


async def test_session_pool_smaller_than_limit_returns_all(client):
    """Pool has 3 questions; limit=10 → return all 3, no error."""
    resp = await client.get("/quiz/java/session?limit=10")
    assert resp.status_code == 200
    assert len(resp.json()) == 3


async def test_session_no_duplicates(client):
    resp = await client.get("/quiz/java/session?limit=10")
    assert resp.status_code == 200
    ids = [q["id"] for q in resp.json()]
    assert len(ids) == len(set(ids)), "Duplicate questions in session!"


async def test_session_correct_answers_never_exposed(client):
    resp = await client.get("/quiz/java/session")
    assert resp.status_code == 200
    for q in resp.json():
        assert "correct_answers" not in q


async def test_session_tags_present(client):
    resp = await client.get("/quiz/java/session")
    assert resp.status_code == 200
    for q in resp.json():
        assert "tags" in q
        assert isinstance(q["tags"], list)


async def test_session_unknown_topic_returns_404(client):
    resp = await client.get("/quiz/nonexistent/session")
    assert resp.status_code == 404


# ── Weak-tag boosting ─────────────────────────────────────────────────────────


async def test_session_boosts_weak_tags(client, db_session):
    """User got concurrency questions wrong repeatedly — should appear more often."""
    user_id = uuid.uuid4()

    # Seed: user got Q_SEARCHING right 5/5, Q_CONCURRENCY wrong 5/5
    submissions = []
    for _ in range(5):
        submissions.append({
            "id": uuid.uuid4(),
            "question_id": Q_SEARCHING["id"],
            "user_id": user_id,
            "answer": ["a"],
            "result": "correct",
            "score": 1.0,
        })
        submissions.append({
            "id": uuid.uuid4(),
            "question_id": Q_CONCURRENCY["id"],
            "user_id": user_id,
            "answer": ["a"],
            "result": "incorrect",
            "score": 0.0,
        })
    await db_session.execute(insert(Submission).values(submissions))
    await db_session.commit()

    # Run 60 sessions of size 1 — concurrency should appear more than searching
    concurrency_count = 0
    searching_count = 0
    for _ in range(60):
        resp = await client.get(f"/quiz/java/session?user_id={user_id}&limit=1")
        assert resp.status_code == 200
        q = resp.json()[0]
        if q["subtopic"] == "concurrency":
            concurrency_count += 1
        elif q["subtopic"] == "collections":
            searching_count += 1

    # Concurrency (weak, weight≈4) should significantly outweigh searching (strong, weight=1)
    # With 3 questions total: concurrency ~57%, searching ~14%, oop ~29%
    # Allow generous tolerance — just assert concurrency > searching
    assert concurrency_count > searching_count, (
        f"Expected concurrency ({concurrency_count}) > searching ({searching_count}) "
        "but weak-tag boosting didn't work"
    )


# ── With user_id, no submissions ─────────────────────────────────────────────


async def test_session_with_user_id_no_history_is_uniform(client):
    """user_id provided but no submissions → falls back to uniform, no error."""
    user_id = uuid.uuid4()
    resp = await client.get(f"/quiz/java/session?user_id={user_id}&limit=3")
    assert resp.status_code == 200
    assert len(resp.json()) == 3
