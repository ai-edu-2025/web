"""AI-generated unlimited adaptive quiz session endpoints.

POST /generate/session/start          — seed DB questions + issue session_id
POST /generate/session/{id}/trigger-batch — fire background OpenAI batch (202)
GET  /generate/session/{id}/next      — pop next question (or pending)
POST /generate/session/{id}/submit    — grade ephemeral question

Correct answers are stored server-side ONLY — never sent in question payloads.
Uses OpenAI API (OPENAI_API_KEY).
"""

from __future__ import annotations

import asyncio
import json
import random
import uuid
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from openai import AsyncOpenAI
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database import get_db
from models import Question, Submission
from routers.quiz import VALID_TOPICS
from schemas import (
    NextQuestionResponse,
    QuestionDetail,
    SessionStartRequest,
    SessionStartResponse,
    SubmitGeneratedRequest,
    SubmitQuizResponse,
    TagPerformance,
    TriggerBatchRequest,
)
from session_store import SessionState, create_session, get_session

router = APIRouter(prefix="/generate", tags=["generate"])

# ── System prompt for batch generation ────────────────────────────────────────

_GEN_SYSTEM = """\
You are a quiz question generator for a software engineering education platform.

Generate exactly 5 multiple-choice quiz questions as a JSON array.
Each question must follow this exact schema:
{
  "prompt": "<clear, specific question text>",
  "choices": [
    {"id": "a", "text": "<option A>"},
    {"id": "b", "text": "<option B>"},
    {"id": "c", "text": "<option C>"},
    {"id": "d", "text": "<option D>"}
  ],
  "correct_answer": "<single letter: a, b, c, or d>",
  "explanation": "<1-2 sentence explanation of why the answer is correct>",
  "tags": ["<tag1>", "<tag2>"],
  "difficulty": "<easy|medium|hard>"
}

RULES:
- Output ONLY a valid JSON array of 5 objects. No text outside the array.
- Questions must test real software engineering knowledge — no trick questions.
- Each question must have exactly 4 choices (a, b, c, d).
- correct_answer must be exactly one of: a, b, c, d.
- Do NOT repeat prompts you are given as "already used".
- Difficulty calibration: for tags with accuracy >= 70% → hard; < 70% → easy or medium; unknown tags → medium.\
"""


# ── Weighted sampling (shared logic with quiz.py) ─────────────────────────────

async def _weighted_sample(
    topic: str,
    user_id: uuid.UUID | None,
    limit: int,
    db: AsyncSession,
) -> list[Question]:
    result = await db.execute(
        select(Question).where(
            Question.topic == topic,
            Question.type.in_(["single_choice", "multi_choice"]),
        )
    )
    pool: list[Question] = list(result.scalars().all())
    if not pool:
        return []

    tag_accuracy: dict[str, tuple[int, int]] = {}
    has_history = False

    if user_id is not None:
        question_ids = [q.id for q in pool]
        sub_result = await db.execute(
            select(Submission).where(
                Submission.user_id == user_id,
                Submission.question_id.in_(question_ids),
            )
        )
        submissions = sub_result.scalars().all()
        if submissions:
            has_history = True
            id_to_tags = {q.id: (q.tags or []) for q in pool}
            tag_counts: dict[str, list] = defaultdict(lambda: [0, 0])
            for sub in submissions:
                for tag in id_to_tags.get(sub.question_id, []):
                    tag_counts[tag][1] += 1
                    if sub.result == "correct":
                        tag_counts[tag][0] += 1
            tag_accuracy = {t: (v[0], v[1]) for t, v in tag_counts.items()}

    def weight(q: Question) -> float:
        tags = q.tags or []
        if not tags:
            return 2.0 if has_history else 1.0
        if not has_history:
            return 1.0
        ws = []
        for tag in tags:
            if tag in tag_accuracy:
                c, t = tag_accuracy[tag]
                ws.append(1.0 + (1.0 - c / t) * 3.0)
            else:
                ws.append(2.0)
        return sum(ws) / len(ws)

    remaining = list(pool)
    selected: list[Question] = []
    target = min(limit, len(remaining))
    while len(selected) < target and remaining:
        ws = [weight(q) for q in remaining]
        (chosen,) = random.choices(remaining, weights=ws, k=1)
        selected.append(chosen)
        remaining.remove(chosen)

    return selected


# ── Background batch generation ───────────────────────────────────────────────

async def _generate_batch(
    state: SessionState,
    topic: str,
    tag_performance: list[TagPerformance],
    recent_wrong_prompts: list[str],
) -> None:
    """Background task: call OpenAI, parse 5 questions, append to ai_queue."""
    try:
        # Build performance table
        perf_lines = [f"Topic: {topic}", "", "Tag performance:"]
        for tp in tag_performance:
            pct = round(tp.correct / tp.total * 100) if tp.total > 0 else 0
            perf_lines.append(f"  - {tp.tag}: {tp.correct}/{tp.total} ({pct}%)")

        already_used = list(state.used_prompts)[:20]  # cap context size
        used_section = ""
        if already_used:
            used_section = "\n\nAlready used prompts (do NOT repeat):\n" + "\n".join(
                f"  - {p}" for p in already_used
            )

        wrong_section = ""
        if recent_wrong_prompts:
            wrong_section = "\n\nRecent wrong answers (target these weak areas):\n" + "\n".join(
                f"  - {p}" for p in recent_wrong_prompts[:5]
            )

        user_content = "\n".join(perf_lines) + used_section + wrong_section + "\n\nGenerate 5 questions."

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=2048,
            messages=[
                {"role": "system", "content": _GEN_SYSTEM},
                {"role": "user", "content": user_content},
            ],
        )
        raw = (response.choices[0].message.content or "").strip()
        questions = json.loads(raw)
        if not isinstance(questions, list):
            return

        async with state.lock:
            for q in questions:
                try:
                    prompt = q["prompt"]
                    if prompt in state.used_prompts:
                        continue
                    correct = q["correct_answer"]
                    key = str(uuid.uuid4())
                    # Store correct answer server-side
                    state.correct_answers_map[key] = [correct]
                    state.used_prompts.add(prompt)
                    # Queue the question WITHOUT correct_answer
                    state.ai_queue.append({
                        "key": key,
                        "prompt": prompt,
                        "choices": q["choices"],
                        "explanation": q.get("explanation"),
                        "tags": q.get("tags", []),
                        "difficulty": q.get("difficulty", "medium"),
                    })
                except (KeyError, TypeError):
                    continue  # skip malformed individual question

    except (json.JSONDecodeError, Exception):
        pass  # silent failure — queue stays empty, next /next call retries
    finally:
        async with state.lock:
            state.generating = False


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/session/start", response_model=SessionStartResponse)
async def start_session(
    body: SessionStartRequest,
    db: AsyncSession = Depends(get_db),
) -> SessionStartResponse:
    if body.topic not in VALID_TOPICS:
        raise HTTPException(status_code=404, detail=f"Unknown topic: {body.topic!r}")

    seed_questions = await _weighted_sample(
        topic=body.topic,
        user_id=body.user_id,
        limit=min(body.seed_limit, 10),
        db=db,
    )

    session_id, state = create_session(body.topic)

    question_details: list[QuestionDetail] = []
    for q in seed_questions:
        key = str(q.id)
        state.correct_answers_map[key] = q.correct_answers or []
        state.used_prompts.add(q.prompt)
        state.db_questions.append({"key": key, "id": str(q.id)})
        question_details.append(
            QuestionDetail(
                id=q.id,
                topic=q.topic,
                subtopic=q.subtopic,
                difficulty=q.difficulty,
                type=q.type,
                prompt=q.prompt,
                tags=q.tags or [],
                choices=q.choices,
                starter_code=q.starter_code,
                test_cases=None,
            )
        )

    return SessionStartResponse(session_id=session_id, questions=question_details)


@router.post("/session/{session_id}/trigger-batch", status_code=202)
async def trigger_batch(
    session_id: str,
    body: TriggerBatchRequest,
) -> dict:
    state = get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if not settings.OPENAI_API_KEY:
        raise HTTPException(status_code=503, detail="AI generation not configured")

    async with state.lock:
        if state.generating:
            return {"status": "already_generating"}
        state.generating = True

    asyncio.create_task(
        _generate_batch(state, state.topic, body.tag_performance, body.recent_wrong_prompts)
    )
    return {"status": "triggered"}


@router.get("/session/{session_id}/next", response_model=NextQuestionResponse)
async def next_question(session_id: str) -> NextQuestionResponse:
    state = get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")

    async with state.lock:
        if state.ai_queue:
            raw = state.ai_queue.pop(0)
            q = QuestionDetail(
                id=uuid.uuid4(),  # ephemeral id — not a real DB row
                topic=state.topic,
                subtopic=raw.get("tags", [""])[0] if raw.get("tags") else "general",
                difficulty=raw["difficulty"],
                type="single_choice",
                prompt=raw["prompt"],
                tags=raw.get("tags", []),
                choices=raw["choices"],
                starter_code=None,
                test_cases=None,
            )
            return NextQuestionResponse(status="ok", question=q, question_key=raw["key"])

        # Queue empty — trigger new batch if not already generating
        if not state.generating:
            state.generating = True
            asyncio.create_task(
                _generate_batch(state, state.topic, [], [])
            )
        return NextQuestionResponse(status="pending")


@router.post("/session/{session_id}/submit", response_model=SubmitQuizResponse)
async def submit_generated(
    session_id: str,
    body: SubmitGeneratedRequest,
) -> SubmitQuizResponse:
    state = get_session(session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Session not found")

    correct = state.correct_answers_map.get(body.question_key)
    if correct is None:
        raise HTTPException(status_code=404, detail="Question key not found in session")

    submitted = sorted(body.answers)
    is_correct = submitted == sorted(correct)
    score = 1.0 if is_correct else 0.0
    outcome = "correct" if is_correct else "incorrect"

    return SubmitQuizResponse(
        result=outcome,
        score=score,
        correct_answers=correct,
        explanation=None,  # explanation available on client from question payload
    )
