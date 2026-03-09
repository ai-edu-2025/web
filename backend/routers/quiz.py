"""Quiz endpoints.

GET  /quiz/{topic}           — list questions for a topic (no correct_answers)
GET  /quiz/{topic}/{id}      — single question detail (no correct_answers)
POST /quiz/{topic}/{id}/submit — submit answer, returns result + correct_answers + explanation
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Question, Submission
from schemas import (
    QuestionDetail,
    QuestionSummary,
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
