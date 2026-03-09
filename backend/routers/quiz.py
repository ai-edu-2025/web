"""Quiz endpoints.

GET  /quiz/{topic}                  — list questions for a topic (no correct_answers)
GET  /quiz/{topic}/session          — adaptive weighted session (no correct_answers)
GET  /quiz/{topic}/{id}             — single question detail (no correct_answers)
POST /quiz/{topic}/{id}/submit      — submit answer, returns result + correct_answers + explanation
"""

from __future__ import annotations

import random
import uuid
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Question, Submission
from schemas import (
    QuestionDetail,
    QuestionSummary,
    SessionResponse,
    SubmitQuizRequest,
    SubmitQuizResponse,
)

router = APIRouter(prefix="/quiz", tags=["quiz"])

VALID_TOPICS = {
    "algorithms",
    "data-structures",
    "ml",
    "deep-learning",
    "cuda",
    "system-design",
    "mlops",
    "java",
}


def _validate_topic(topic: str) -> None:
    if topic not in VALID_TOPICS:
        raise HTTPException(status_code=404, detail=f"Unknown topic: {topic!r}")


@router.get("/{topic}", response_model=list[QuestionSummary])
async def list_questions(topic: str, db: AsyncSession = Depends(get_db)):
    _validate_topic(topic)
    result = await db.execute(
        select(Question).where(Question.topic == topic).order_by(Question.created_at)
    )
    return result.scalars().all()


@router.get("/{topic}/session", response_model=SessionResponse)
async def get_session(
    topic: str,
    user_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Return a weighted-sampled ordered question pool for an adaptive quiz session.

    Weight formula per tag: 1 + (1 - accuracy) * 3  → range [1, 4]
    Unknown tags (no history): weight 2.0
    No history at all: uniform weight 1.0
    """
    _validate_topic(topic)

    # 1. Fetch all quiz questions for topic
    result = await db.execute(
        select(Question).where(
            Question.topic == topic,
            Question.type.in_(["single_choice", "multi_choice"]),
        )
    )
    pool: list[Question] = list(result.scalars().all())
    if not pool:
        return []

    # 2. Compute per-tag accuracy from user history
    tag_accuracy: dict[str, tuple[int, int]] = {}  # tag → (correct, total)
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
            # Map question_id → tags
            id_to_tags = {q.id: (q.tags or []) for q in pool}
            tag_counts: dict[str, list[int, int]] = defaultdict(lambda: [0, 0])
            for sub in submissions:
                for tag in id_to_tags.get(sub.question_id, []):
                    tag_counts[tag][1] += 1  # total
                    if sub.result == "correct":
                        tag_counts[tag][0] += 1  # correct
            tag_accuracy = {t: (v[0], v[1]) for t, v in tag_counts.items()}

    # 3. Compute weight per question
    def question_weight(q: Question) -> float:
        tags = q.tags or []
        if not tags:
            return 2.0 if has_history else 1.0
        if not has_history:
            return 1.0
        weights = []
        for tag in tags:
            if tag in tag_accuracy:
                correct, total = tag_accuracy[tag]
                accuracy = correct / total
                weights.append(1.0 + (1.0 - accuracy) * 3.0)
            else:
                weights.append(2.0)  # unknown tag — slight boost
        return sum(weights) / len(weights)

    # 4. Weighted sample WITHOUT replacement
    remaining = list(pool)
    selected: list[Question] = []
    target = min(limit, len(remaining))

    while len(selected) < target and remaining:
        weights = [question_weight(q) for q in remaining]
        (chosen,) = random.choices(remaining, weights=weights, k=1)
        selected.append(chosen)
        remaining.remove(chosen)

    # 5. Build response — correct_answers excluded
    return [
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
        for q in selected
    ]


@router.get("/{topic}/{question_id}", response_model=QuestionDetail)
async def get_question(topic: str, question_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    _validate_topic(topic)
    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.topic == topic)
    )
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")

    # Build response — correct_answers deliberately excluded
    return QuestionDetail(
        id=question.id,
        topic=question.topic,
        subtopic=question.subtopic,
        difficulty=question.difficulty,
        type=question.type,
        prompt=question.prompt,
        tags=question.tags or [],
        choices=question.choices,
        starter_code=question.starter_code,
        test_cases=None,  # quiz questions have no test cases
    )


@router.post("/{topic}/{question_id}/submit", response_model=SubmitQuizResponse)
async def submit_quiz(
    topic: str,
    question_id: uuid.UUID,
    body: SubmitQuizRequest,
    db: AsyncSession = Depends(get_db),
):
    _validate_topic(topic)
    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.topic == topic)
    )
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")
    if question.type not in ("single_choice", "multi_choice"):
        raise HTTPException(status_code=400, detail="Use the code endpoint for coding questions")

    correct: list[str] = question.correct_answers or []
    submitted = sorted(body.answers)
    is_correct = submitted == sorted(correct)
    score = 1.0 if is_correct else 0.0
    outcome = "correct" if is_correct else "incorrect"

    submission = Submission(
        question_id=question.id,
        user_id=body.user_id,  # localStorage UUID or None
        answer=body.answers,
        result=outcome,
        score=score,
    )
    db.add(submission)
    # session commits via get_db dependency

    return SubmitQuizResponse(
        result=outcome,
        score=score,
        correct_answers=correct,
        explanation=question.explanation,
    )
