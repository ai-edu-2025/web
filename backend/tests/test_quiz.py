"""Quiz endpoint tests.

Security-critical: correct_answers must NEVER appear in GET responses.
"""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import insert

from models import Question

SAMPLE_SINGLE = {
    "id": uuid.uuid4(),
    "topic": "algorithms",
    "subtopic": "binary search",
    "difficulty": "medium",
    "type": "single_choice",
    "prompt": "What is the time complexity of binary search?",
    "choices": [{"id": "a", "text": "O(n)"}, {"id": "b", "text": "O(log n)"}],
    "correct_answers": ["b"],
    "explanation": "Binary search is O(log n).",
    "tags": ["searching", "complexity"],
}

SAMPLE_MULTI = {
    "id": uuid.uuid4(),
    "topic": "algorithms",
    "subtopic": "sorting",
    "difficulty": "easy",
    "type": "multi_choice",
    "prompt": "Which are O(n log n) sorting algorithms?",
    "choices": [
        {"id": "a", "text": "Merge sort"},
        {"id": "b", "text": "Quick sort"},
        {"id": "c", "text": "Bubble sort"},
    ],
    "correct_answers": ["a", "b"],
    "explanation": "Merge sort and quick sort are O(n log n) on average.",
    "tags": ["sorting", "complexity"],
}


@pytest.fixture(autouse=True)
async def seed(db_session):
    await db_session.execute(insert(Question).values([SAMPLE_SINGLE, SAMPLE_MULTI]))
    await db_session.commit()


# ── List endpoint ────────────────────────────────────────────────────────────


async def test_list_questions_returns_200(client):
    resp = await client.get("/quiz/algorithms")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 2


async def test_list_questions_does_not_expose_correct_answers(client):
    """SECURITY: correct_answers must never appear in list responses."""
    resp = await client.get("/quiz/algorithms")
    assert resp.status_code == 200
    for q in resp.json():
        assert "correct_answers" not in q, "correct_answers leaked in list response!"


async def test_list_questions_includes_tags(client):
    resp = await client.get("/quiz/algorithms")
    assert resp.status_code == 200
    for q in resp.json():
        assert "tags" in q
        assert isinstance(q["tags"], list)


async def test_list_questions_unknown_topic_returns_404(client):
    resp = await client.get("/quiz/nonexistent-topic")
    assert resp.status_code == 404


async def test_java_topic_is_valid(client):
    """java is a registered topic — empty list is still 200, not 404."""
    resp = await client.get("/quiz/java")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ── Detail endpoint ──────────────────────────────────────────────────────────


async def test_get_question_returns_200(client):
    resp = await client.get(f"/quiz/algorithms/{SAMPLE_SINGLE['id']}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == str(SAMPLE_SINGLE["id"])
    assert data["topic"] == "algorithms"


async def test_get_question_does_not_expose_correct_answers(client):
    """SECURITY: correct_answers must never appear in single-question GET response."""
    resp = await client.get(f"/quiz/algorithms/{SAMPLE_SINGLE['id']}")
    assert resp.status_code == 200
    data = resp.json()
    assert "correct_answers" not in data, "correct_answers leaked in detail response!"


async def test_get_question_includes_tags(client):
    resp = await client.get(f"/quiz/algorithms/{SAMPLE_SINGLE['id']}")
    assert resp.status_code == 200
    data = resp.json()
    assert "tags" in data
    assert isinstance(data["tags"], list)
    assert "searching" in data["tags"]


async def test_get_question_not_found_returns_404(client):
    resp = await client.get(f"/quiz/algorithms/{uuid.uuid4()}")
    assert resp.status_code == 404


async def test_get_question_wrong_topic_returns_404(client):
    resp = await client.get(f"/quiz/ml/{SAMPLE_SINGLE['id']}")
    assert resp.status_code == 404


# ── Submit endpoint ──────────────────────────────────────────────────────────


async def test_submit_correct_single_choice(client):
    resp = await client.post(
        f"/quiz/algorithms/{SAMPLE_SINGLE['id']}/submit",
        json={"answers": ["b"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] == "correct"
    assert data["score"] == 1.0
    assert data["correct_answers"] == ["b"]
    assert data["explanation"] is not None


async def test_submit_incorrect_single_choice(client):
    resp = await client.post(
        f"/quiz/algorithms/{SAMPLE_SINGLE['id']}/submit",
        json={"answers": ["a"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] == "incorrect"
    assert data["score"] == 0.0
    # correct_answers ARE returned after submission (that's intentional)
    assert data["correct_answers"] == ["b"]


async def test_submit_correct_multi_choice(client):
    resp = await client.post(
        f"/quiz/algorithms/{SAMPLE_MULTI['id']}/submit",
        json={"answers": ["a", "b"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] == "correct"
    assert data["score"] == 1.0


async def test_submit_partial_multi_choice_is_incorrect(client):
    resp = await client.post(
        f"/quiz/algorithms/{SAMPLE_MULTI['id']}/submit",
        json={"answers": ["a"]},
    )
    assert resp.status_code == 200
    assert resp.json()["result"] == "incorrect"


async def test_submit_returns_explanation(client):
    resp = await client.post(
        f"/quiz/algorithms/{SAMPLE_SINGLE['id']}/submit",
        json={"answers": ["b"]},
    )
    assert resp.status_code == 200
    assert "Binary search" in resp.json()["explanation"]


async def test_submit_accepts_user_id(client):
    """user_id (localStorage UUID) is accepted and stored on submission."""
    user_id = str(uuid.uuid4())
    resp = await client.post(
        f"/quiz/algorithms/{SAMPLE_SINGLE['id']}/submit",
        json={"answers": ["b"], "user_id": user_id},
    )
    assert resp.status_code == 200
    assert resp.json()["result"] == "correct"
