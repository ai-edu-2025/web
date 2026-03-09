"""AI Coach endpoint tests.

All Claude API calls are mocked — no real API key required.
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest


# ── Helpers ───────────────────────────────────────────────────────────────────

VALID_PAYLOAD = {
    "topic": "java",
    "tag_performance": [
        {"tag": "concurrency", "correct": 1, "total": 5},
        {"tag": "collections", "correct": 4, "total": 5},
    ],
    "recent_wrong_prompts": ["What does volatile guarantee?"],
}

MOCK_CLAUDE_JSON = json.dumps({
    "summary": "You're doing well in collections but concurrency needs work.",
    "resources": [
        {
            "title": "Java Concurrency in Practice",
            "type": "book",
            "why": "Deep dive into Java memory model and threading primitives.",
        },
        {
            "title": "Java Documentation — java.util.concurrent",
            "type": "article",
            "why": "Official reference for all concurrent utilities.",
        },
    ],
})


def _mock_anthropic(json_body: str = MOCK_CLAUDE_JSON):
    """Return a patched anthropic.Anthropic whose messages.create returns json_body."""
    mock_msg = MagicMock()
    mock_msg.content = [MagicMock(text=json_body)]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_msg

    mock_anthropic_cls = MagicMock(return_value=mock_client)
    return mock_anthropic_cls


# ── Happy path ────────────────────────────────────────────────────────────────


async def test_coach_returns_summary_and_resources(client):
    with patch("routers.coach.anthropic.Anthropic", _mock_anthropic()):
        with patch("routers.coach.settings") as mock_settings:
            mock_settings.ANTHROPIC_API_KEY = "test-key"
            resp = await client.post("/coach", json=VALID_PAYLOAD)

    assert resp.status_code == 200
    data = resp.json()
    assert "summary" in data
    assert isinstance(data["summary"], str)
    assert len(data["summary"]) > 0
    assert "resources" in data
    assert isinstance(data["resources"], list)
    assert len(data["resources"]) == 2


async def test_coach_resource_fields(client):
    with patch("routers.coach.anthropic.Anthropic", _mock_anthropic()):
        with patch("routers.coach.settings") as mock_settings:
            mock_settings.ANTHROPIC_API_KEY = "test-key"
            resp = await client.post("/coach", json=VALID_PAYLOAD)

    assert resp.status_code == 200
    resource = resp.json()["resources"][0]
    assert "title" in resource
    assert "type" in resource
    assert "why" in resource
    assert resource["type"] in ("book", "video", "article", "course")


async def test_coach_no_api_key_returns_503(client):
    with patch("routers.coach.settings") as mock_settings:
        mock_settings.ANTHROPIC_API_KEY = ""
        resp = await client.post("/coach", json=VALID_PAYLOAD)

    assert resp.status_code == 503
    assert "not configured" in resp.json()["detail"]


async def test_coach_caps_wrong_prompts_to_5(client):
    """Even if 10 wrong prompts are sent, only 5 are forwarded to Claude."""
    payload = {**VALID_PAYLOAD, "recent_wrong_prompts": [f"Q{i}" for i in range(10)]}
    captured_calls = []

    def mock_create(**kwargs):
        captured_calls.append(kwargs)
        mock_msg = MagicMock()
        mock_msg.content = [MagicMock(text=MOCK_CLAUDE_JSON)]
        return mock_msg

    mock_client = MagicMock()
    mock_client.messages.create.side_effect = mock_create
    mock_anthropic_cls = MagicMock(return_value=mock_client)

    with patch("routers.coach.anthropic.Anthropic", mock_anthropic_cls):
        with patch("routers.coach.settings") as mock_settings:
            mock_settings.ANTHROPIC_API_KEY = "test-key"
            resp = await client.post("/coach", json=payload)

    assert resp.status_code == 200
    user_content = captured_calls[0]["messages"][0]["content"]
    # Count how many Q{i} lines appear in the user message
    q_lines = [line for line in user_content.splitlines() if line.strip().startswith("- Q")]
    assert len(q_lines) <= 5


async def test_coach_empty_tag_performance(client):
    """No tag performance → coach should still respond."""
    payload = {"topic": "java", "tag_performance": [], "recent_wrong_prompts": []}
    with patch("routers.coach.anthropic.Anthropic", _mock_anthropic()):
        with patch("routers.coach.settings") as mock_settings:
            mock_settings.ANTHROPIC_API_KEY = "test-key"
            resp = await client.post("/coach", json=payload)

    assert resp.status_code == 200


async def test_coach_malformed_claude_response_returns_502(client):
    bad_json = "not valid json at all"
    with patch("routers.coach.anthropic.Anthropic", _mock_anthropic(bad_json)):
        with patch("routers.coach.settings") as mock_settings:
            mock_settings.ANTHROPIC_API_KEY = "test-key"
            resp = await client.post("/coach", json=VALID_PAYLOAD)

    assert resp.status_code == 502
    assert "malformed" in resp.json()["detail"]


async def test_coach_missing_summary_key_returns_502(client):
    bad_payload = json.dumps({"resources": []})  # missing "summary"
    with patch("routers.coach.anthropic.Anthropic", _mock_anthropic(bad_payload)):
        with patch("routers.coach.settings") as mock_settings:
            mock_settings.ANTHROPIC_API_KEY = "test-key"
            resp = await client.post("/coach", json=VALID_PAYLOAD)

    assert resp.status_code == 502
