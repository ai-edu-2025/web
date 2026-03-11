"""Pydantic request / response schemas.

Security rule: correct_answers and hidden test_cases are NEVER included
in any GET response — only returned in SubmitQuizResponse after submission.
"""

from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict

# ---------------------------------------------------------------------------
# Quiz
# ---------------------------------------------------------------------------


class ChoiceSchema(BaseModel):
    id: str
    text: str


class QuestionSummary(BaseModel):
    """Minimal question info for list endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    topic: str
    subtopic: str
    difficulty: str
    type: str
    prompt: str
    tags: list[str] = []


class QuestionDetail(QuestionSummary):
    """Full question detail — correct_answers intentionally excluded."""

    choices: list[ChoiceSchema] | None = None
    starter_code: str | None = None
    # Only visible test cases (hidden=False) are included — see router
    test_cases: list[dict[str, Any]] | None = None


class SubmitQuizRequest(BaseModel):
    answers: list[str]  # list of selected choice ids, e.g. ["a"] or ["a", "c"]
    user_id: uuid.UUID | None = None  # localStorage UUID; nullable (Phase 1 no auth)


class TestCaseResult(BaseModel):
    input: str
    expected_output: str
    actual_output: str | None
    passed: bool
    hidden: bool


class SubmitQuizResponse(BaseModel):
    result: str  # "correct" | "incorrect"
    score: float  # 0.0 – 1.0
    correct_answers: list[str]
    explanation: str | None


# ---------------------------------------------------------------------------
# Code judge
# ---------------------------------------------------------------------------


class SubmitCodeRequest(BaseModel):
    code: str
    language_id: int  # Judge0 language id (e.g. 71=Python 3, 54=C++17, 62=Java)


class SubmitCodeResponse(BaseModel):
    result: str  # "accepted" | "wrong_answer" | "time_limit" | "runtime_error" | "compile_error"
    score: float  # fraction of test cases passed
    test_results: list[TestCaseResult]
    stdout: str | None = None
    stderr: str | None = None
    time_ms: int | None = None
    memory_kb: int | None = None


# Session (adaptive question pool)
SessionResponse = list[QuestionDetail]


# ---------------------------------------------------------------------------
# AI Hint
# ---------------------------------------------------------------------------


class HintRequest(BaseModel):
    question_id: uuid.UUID
    topic: str
    user_code: str | None = None  # optional, only for coding questions


class HintResponse(BaseModel):
    hint: str


# ---------------------------------------------------------------------------
# AI Coach
# ---------------------------------------------------------------------------


class TagPerformance(BaseModel):
    tag: str
    correct: int
    total: int


class CoachRequest(BaseModel):
    topic: str
    tag_performance: list[TagPerformance]
    recent_wrong_prompts: list[str] = []  # capped to 5 before sending to the model


class CoachResource(BaseModel):
    title: str
    type: str  # "book" | "video" | "article" | "course"
    why: str


class CoachResponse(BaseModel):
    summary: str
    resources: list[CoachResource]


# ---------------------------------------------------------------------------
# AI Generate Session
# ---------------------------------------------------------------------------


class SessionStartRequest(BaseModel):
    topic: str
    user_id: uuid.UUID | None = None
    seed_limit: int = 10  # max DB questions to seed


class SessionStartResponse(BaseModel):
    session_id: str
    questions: list[QuestionDetail]  # correct_answers excluded


class TriggerBatchRequest(BaseModel):
    tag_performance: list[TagPerformance] = []
    recent_wrong_prompts: list[str] = []


class NextQuestionResponse(BaseModel):
    status: str  # "ok" | "pending"
    question: QuestionDetail | None = None
    question_key: str | None = None  # opaque key for submit


class SubmitGeneratedRequest(BaseModel):
    question_key: str
    answers: list[str]
    user_id: uuid.UUID | None = None
