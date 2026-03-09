"""AI Coach endpoint.

POST /coach — returns a performance summary and study resource recommendations.
Never reveals quiz answers or correct choices.
"""

from __future__ import annotations

import json

import anthropic
from fastapi import APIRouter, HTTPException

from config import settings
from schemas import CoachRequest, CoachResource, CoachResponse

router = APIRouter(prefix="/coach", tags=["coach"])

_SYSTEM_PROMPT = """\
You are a supportive study coach for a software engineering education platform.

The student will share their quiz performance broken down by topic tags, plus some \
questions they got wrong. Your job is to:
1. Write a 2-3 sentence honest but encouraging performance summary.
2. Recommend 3-5 specific study resources (books, videos, articles, or courses) \
   that directly address their weak areas.

STRICT RULES:
- NEVER mention, hint at, or reveal the correct answer to any quiz question.
- NEVER solve or explain any specific quiz question shown to you.
- Focus only on the underlying concepts and where to learn them.
- Be specific: name real books, YouTube channels, documentation pages, or courses.

Respond with ONLY a valid JSON object in this exact format:
{
  "summary": "<2-3 sentence performance summary>",
  "resources": [
    {"title": "<resource title>", "type": "<book|video|article|course>", "why": "<one sentence — why this helps>"},
    ...
  ]
}
Do not include any text outside the JSON object.\
"""


@router.post("", response_model=CoachResponse)
async def get_coaching(body: CoachRequest) -> CoachResponse:
    if not settings.ANTHROPIC_API_KEY:
        raise HTTPException(status_code=503, detail="AI coach service not configured")

    # Build performance table
    perf_lines = ["Tag performance:"]
    for tp in body.tag_performance:
        pct = round(tp.correct / tp.total * 100) if tp.total > 0 else 0
        perf_lines.append(f"  - {tp.tag}: {tp.correct}/{tp.total} correct ({pct}%)")

    # Cap wrong prompts
    wrong = body.recent_wrong_prompts[:5]
    wrong_section = ""
    if wrong:
        wrong_section = "\n\nRecent questions answered incorrectly (DO NOT reveal answers):\n"
        wrong_section += "\n".join(f"  - {p}" for p in wrong)

    user_content = (
        f"Topic: {body.topic}\n\n"
        + "\n".join(perf_lines)
        + wrong_section
        + "\n\nPlease give me a performance summary and study recommendations."
    )

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )

    raw = message.content[0].text.strip()

    try:
        data = json.loads(raw)
        return CoachResponse(
            summary=data["summary"],
            resources=[CoachResource(**r) for r in data.get("resources", [])],
        )
    except (json.JSONDecodeError, KeyError) as e:
        raise HTTPException(
            status_code=502,
            detail=f"Coach returned malformed response: {e}",
        )
