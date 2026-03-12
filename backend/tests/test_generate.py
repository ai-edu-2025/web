"""Tests for AI-generated unlimited quiz session endpoints.

All OpenAI API calls are mocked — no real API key required.
Session store is reset between tests via direct manipulation.
"""

from __future__ import annotations

import asyncio
import json
import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy import insert

from models import Question
import session_store as store

# ── Fixtures ──────────────────────────────────────────────────────────────────

Q_JAVA = {
    "id": uuid.uuid4(),
    "topic": "java",
    "subtopic": "oop",
    "difficulty": "easy",
    "type": "single_choice",
    "prompt": "What is polymorphism?",
    "choices": [{"id": "a", "text": "Many forms"}, {"id": "b", "text": "One form"}],
    "correct_answers": ["a"],
    "explanation": "Poly = many.",
    "tags": ["oop"],
}


@pytest.fixture(autouse=True)
async def seed(db_session):
    await db_session.execute(insert(Question).values([Q_JAVA]))
    await db_session.commit()


@pytest.fixture(autouse=True)
def clear_store():
    """Reset in-process session store between tests."""
    store._sessions.clear()
    yield
    store._sessions.clear()


MOCK_BATCH = json.dumps([
    {
        "prompt": f"Generated Q{i}?",
        "choices": [
            {"id": "a", "text": "Option A"},
            {"id": "b", "text": "Option B"},
            {"id": "c", "text": "Option C"},
            {"id": "d", "text": "Option D"},
        ],
        "correct_answer": "a",
        "explanation": "A is correct.",
        "tags": ["oop"],
        "difficulty": "medium",
    }
    for i in range(5)
])


def _mock_openai(json_body: str = MOCK_BATCH):
    mock_choice = MagicMock()
    mock_choice.message.content = json_body
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    mock_create = AsyncMock(return_value=mock_response)
    mock_completions = MagicMock()
    mock_completions.create = mock_create
    mock_chat = MagicMock()
    mock_chat.completions = mock_completions
    mock_client = MagicMock()
    mock_client.chat = mock_chat
    return MagicMock(return_value=mock_client)


# ── POST /generate/session/start ──────────────────────────────────────────────


async def test_start_returns_session_id_and_questions(client):
    resp = await client.post("/generate/session/start", json={"topic": "java"})
    assert resp.status_code == 200
    data = resp.json()
    assert "session_id" in data
    assert isinstance(data["session_id"], str)
    assert isinstance(data["questions"], list)
    assert len(data["questions"]) >= 1


async def test_start_questions_have_no_correct_answers(client):
    resp = await client.post("/generate/session/start", json={"topic": "java"})
    assert resp.status_code == 200
    for q in resp.json()["questions"]:
        assert "correct_answers" not in q


async def test_start_stores_correct_answers_server_side(client):
    resp = await client.post("/generate/session/start", json={"topic": "java"})
    assert resp.status_code == 200
    session_id = resp.json()["session_id"]
    state = store.get_session(session_id)
    assert state is not None
    # correct_answers_map must be populated
    assert len(state.correct_answers_map) >= 1


async def test_start_unknown_topic_returns_404(client):
    resp = await client.post("/generate/session/start", json={"topic": "nope"})
    assert resp.status_code == 404


async def test_start_respects_seed_limit(client):
    resp = await client.post(
        "/generate/session/start", json={"topic": "java", "seed_limit": 1}
    )
    assert resp.status_code == 200
    assert len(resp.json()["questions"]) <= 1


async def test_start_accepts_seed_limit_up_to_50(client):
    """Test mode can request up to 50 questions."""
    resp = await client.post(
        "/generate/session/start", json={"topic": "java", "seed_limit": 50}
    )
    assert resp.status_code == 200
    questions = resp.json()["questions"]
    assert len(questions) <= 50
    # Topic may have fewer than 50; we just ensure backend accepts the request
    assert len(questions) >= 1


# ── POST /generate/session/{id}/trigger-batch ─────────────────────────────────


async def test_trigger_batch_returns_202(client):
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]

    with patch("routers.generate.AsyncOpenAI", _mock_openai()):
        with patch("routers.generate.settings") as ms:
            ms.OPENAI_API_KEY = "test-key"
            resp = await client.post(
                f"/generate/session/{session_id}/trigger-batch",
                json={"tag_performance": [], "recent_wrong_prompts": []},
            )

    assert resp.status_code == 202


async def test_trigger_batch_unknown_session_404(client):
    resp = await client.post(
        "/generate/session/deadbeef/trigger-batch",
        json={"tag_performance": []},
    )
    assert resp.status_code == 404


async def test_trigger_batch_no_api_key_503(client):
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]

    with patch("routers.generate.settings") as ms:
        ms.OPENAI_API_KEY = ""
        resp = await client.post(
            f"/generate/session/{session_id}/trigger-batch",
            json={"tag_performance": []},
        )
    assert resp.status_code == 503


async def test_trigger_batch_populates_queue(client):
    """After trigger + await, ai_queue should have 5 questions."""
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]
    state = store.get_session(session_id)

    # Keep patches active while background task runs
    with patch("routers.generate.AsyncOpenAI", _mock_openai()):
        with patch("routers.generate.settings") as ms:
            ms.OPENAI_API_KEY = "test-key"
            await client.post(
                f"/generate/session/{session_id}/trigger-batch",
                json={"tag_performance": []},
            )
            # Yield inside the patch context so background task sees the mock
            await asyncio.sleep(0.1)

    assert len(state.ai_queue) == 5
    assert not state.generating


# ── GET /generate/session/{id}/next ──────────────────────────────────────────


async def test_next_returns_pending_when_queue_empty(client):
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]

    with patch("routers.generate.settings") as ms:
        ms.OPENAI_API_KEY = ""  # prevent real batch trigger
        with patch("routers.generate.asyncio.create_task"):
            resp = await client.get(f"/generate/session/{session_id}/next")

    assert resp.status_code == 200
    assert resp.json()["status"] == "pending"
    assert resp.json()["question"] is None


async def test_next_returns_question_when_queue_populated(client):
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]
    state = store.get_session(session_id)

    # Manually seed the queue + correct_answers_map
    key = str(uuid.uuid4())
    state.correct_answers_map[key] = ["a"]
    state.ai_queue.append({
        "key": key,
        "prompt": "What is OOP?",
        "choices": [{"id": "a", "text": "A"}, {"id": "b", "text": "B"},
                    {"id": "c", "text": "C"}, {"id": "d", "text": "D"}],
        "explanation": "OOP is object-oriented programming.",
        "tags": ["oop"],
        "difficulty": "easy",
    })

    resp = await client.get(f"/generate/session/{session_id}/next")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["question"] is not None
    assert "correct_answers" not in data["question"]
    assert data["question_key"] == key
    # Queue should now be empty
    assert len(state.ai_queue) == 0


async def test_next_unknown_session_404(client):
    resp = await client.get("/generate/session/deadbeef/next")
    assert resp.status_code == 404


# ── POST /generate/session/{id}/submit ───────────────────────────────────────


async def test_submit_correct_answer(client):
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]
    state = store.get_session(session_id)

    key = str(uuid.uuid4())
    state.correct_answers_map[key] = ["a"]

    resp = await client.post(
        f"/generate/session/{session_id}/submit",
        json={"question_key": key, "answers": ["a"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] == "correct"
    assert data["score"] == 1.0
    assert data["correct_answers"] == ["a"]


async def test_submit_incorrect_answer(client):
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]
    state = store.get_session(session_id)

    key = str(uuid.uuid4())
    state.correct_answers_map[key] = ["a"]

    resp = await client.post(
        f"/generate/session/{session_id}/submit",
        json={"question_key": key, "answers": ["b"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["result"] == "incorrect"
    assert data["score"] == 0.0
    assert data["correct_answers"] == ["a"]


async def test_submit_unknown_key_404(client):
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]

    resp = await client.post(
        f"/generate/session/{session_id}/submit",
        json={"question_key": "nonexistent", "answers": ["a"]},
    )
    assert resp.status_code == 404


async def test_submit_unknown_session_404(client):
    resp = await client.post(
        "/generate/session/deadbeef/submit",
        json={"question_key": "k", "answers": ["a"]},
    )
    assert resp.status_code == 404


# ── Malformed OpenAI response ─────────────────────────────────────────────────


async def test_malformed_openai_json_handled_gracefully(client):
    """If OpenAI returns garbage JSON, queue stays empty — no crash."""
    start = await client.post("/generate/session/start", json={"topic": "java"})
    session_id = start.json()["session_id"]
    state = store.get_session(session_id)

    with patch("routers.generate.AsyncOpenAI", _mock_openai("not json at all")):
        with patch("routers.generate.settings") as ms:
            ms.OPENAI_API_KEY = "test-key"
            await client.post(
                f"/generate/session/{session_id}/trigger-batch",
                json={"tag_performance": []},
            )
            await asyncio.sleep(0.25)  # allow background task to finish (patch must stay active)
    assert len(state.ai_queue) == 0
    assert not state.generating
