"""Code judge endpoints.

GET  /code/{topic}/{id}        — coding problem + starter code (hidden test cases excluded)
POST /code/{topic}/{id}/submit — submit code → Judge0 → pass/fail per test case
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from judge0_client import judge0_result_to_outcome, run_code
from models import Question, Submission
from schemas import (
    QuestionDetail,
    SubmitCodeRequest,
    SubmitCodeResponse,
    TestCaseResult,
)

router = APIRouter(prefix="/code", tags=["code"])

VALID_TOPICS = {
    "algorithms",
    "data-structures",
    "ml",
    "deep-learning",
    "cuda",
    "system-design",
    "mlops",
}


def _validate_topic(topic: str) -> None:
    if topic not in VALID_TOPICS:
        raise HTTPException(status_code=404, detail=f"Unknown topic: {topic!r}")


@router.get("/{topic}/{question_id}", response_model=QuestionDetail)
async def get_coding_problem(
    topic: str, question_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    _validate_topic(topic)
    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.topic == topic)
    )
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")
    if question.type != "coding":
        raise HTTPException(status_code=400, detail="Use the quiz endpoint for choice questions")

    # Only expose visible test cases — hidden ones stay server-side
    visible_cases = [
        tc for tc in (question.test_cases or []) if not tc.get("hidden", False)
    ]

    return QuestionDetail(
        id=question.id,
        topic=question.topic,
        subtopic=question.subtopic,
        difficulty=question.difficulty,
        type=question.type,
        prompt=question.prompt,
        choices=None,
        starter_code=question.starter_code,
        test_cases=visible_cases,
    )


@router.post("/{topic}/{question_id}/submit", response_model=SubmitCodeResponse)
async def submit_code(
    topic: str,
    question_id: uuid.UUID,
    body: SubmitCodeRequest,
    db: AsyncSession = Depends(get_db),
):
    _validate_topic(topic)
    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.topic == topic)
    )
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")
    if question.type != "coding":
        raise HTTPException(status_code=400, detail="Use the quiz endpoint for choice questions")

    test_cases: list[dict] = question.test_cases or []
    if not test_cases:
        raise HTTPException(status_code=422, detail="Question has no test cases")

    # Run each test case through Judge0
    test_results: list[TestCaseResult] = []
    passed = 0
    last_stdout = last_stderr = None
    last_time_ms = last_memory_kb = None

    for tc in test_cases:
        j0 = await run_code(
            source_code=body.code,
            language_id=body.language_id,
            stdin=tc.get("input", ""),
            expected_output=tc.get("expected_output", ""),
        )
        status_id = j0["status"]["id"]
        actual_output = (j0.get("stdout") or "").rstrip("\n")
        expected = tc.get("expected_output", "").rstrip("\n")
        tc_passed = status_id == 3 and actual_output == expected

        if tc_passed:
            passed += 1

        last_stdout = j0.get("stdout")
        last_stderr = j0.get("stderr") or j0.get("compile_output")
        if j0.get("time"):
            last_time_ms = int(float(j0["time"]) * 1000)
        if j0.get("memory"):
            last_memory_kb = int(j0["memory"])

        test_results.append(
            TestCaseResult(
                input=tc.get("input", ""),
                expected_output=tc.get("expected_output", ""),
                actual_output=actual_output,
                passed=tc_passed,
                hidden=tc.get("hidden", False),
            )
        )

    score = passed / len(test_cases)
    if passed == len(test_cases):
        overall_result = "accepted"
    elif passed > 0:
        overall_result = "wrong_answer"
    else:
        # Derive from last non-passing status
        last_j0_status = j0["status"]["id"]  # j0 is bound from the last loop iteration
        overall_result = judge0_result_to_outcome(last_j0_status)

    submission = Submission(
        question_id=question.id,
        user_id=None,
        code=body.code,
        result=overall_result,
        score=score,
        stdout=last_stdout,
        stderr=last_stderr,
        time_ms=last_time_ms,
        memory_kb=last_memory_kb,
    )
    db.add(submission)

    return SubmitCodeResponse(
        result=overall_result,
        score=score,
        test_results=test_results,
        stdout=last_stdout,
        stderr=last_stderr,
        time_ms=last_time_ms,
        memory_kb=last_memory_kb,
    )
