"""AI Hint endpoint.

POST /hint — returns a conceptual hint only. Never reveals full solutions or working code.
Uses OpenAI API (OPENAI_API_KEY).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from openai import AsyncOpenAI
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database import get_db
from models import Question
from schemas import HintRequest, HintResponse

router = APIRouter(prefix="/hint", tags=["hint"])

_SYSTEM_PROMPT = """\
You are a Socratic teaching assistant for a software engineering education platform.

Your ONLY job is to give the student a conceptual nudge — point them toward the right \
concept, technique, or way of thinking. You must NEVER:
- Provide working code
- Give the complete solution
- Reveal the correct answer directly
- Write pseudocode that is trivially convertible to the answer

Instead, guide the student by:
- Naming the relevant concept or algorithm they should consider
- Asking a guiding question that helps them see what they are missing
- Suggesting what to think about without telling them the outcome

Keep your response concise (2–4 sentences maximum).\
"""


@router.post("", response_model=HintResponse)
async def get_hint(body: HintRequest, db: AsyncSession = Depends(get_db)):
    if not settings.OPENAI_API_KEY:
        raise HTTPException(status_code=503, detail="AI hint service not configured")

    result = await db.execute(select(Question).where(Question.id == body.question_id))
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")

    user_content = (
        f"Topic: {question.topic}\nSubtopic: {question.subtopic}\n\nQuestion:\n{question.prompt}"
    )
    if body.user_code:
        user_content += f"\n\nMy current code:\n```\n{body.user_code}\n```"
    user_content += "\n\nPlease give me a conceptual hint."

    client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=256,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
    )
    hint_text = response.choices[0].message.content or ""
    return HintResponse(hint=hint_text)
