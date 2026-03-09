import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    # topic: one of algorithms, data-structures, ml, deep-learning, cuda, system-design, mlops
    topic: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    subtopic: Mapped[str] = mapped_column(String(128), nullable=False)
    # difficulty: easy / medium / hard / expert
    difficulty: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    # type: single_choice / multi_choice / coding
    type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)

    # Tags for adaptive session weighting (e.g. ["concurrency", "jvm"])
    tags: Mapped[list | None] = mapped_column(JSON, nullable=True, server_default="'[]'")

    # Quiz-only fields (nullable for coding questions)
    choices: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    correct_answers: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Coding-only fields (nullable for quiz questions)
    starter_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    test_cases: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    submissions: Mapped[list["Submission"]] = relationship(
        "Submission", back_populates="question", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Question id={self.id} topic={self.topic!r} type={self.type!r}>"


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Phase 1: no auth — user_id is nullable
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)

    # Coding submissions
    code: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Quiz submissions — list of selected choice ids
    answer: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # result: accepted / wrong_answer / time_limit / runtime_error /
    #         compile_error / correct / incorrect
    result: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Judge0 / runner output
    stdout: Mapped[str | None] = mapped_column(Text, nullable=True)
    stderr: Mapped[str | None] = mapped_column(Text, nullable=True)
    time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    memory_kb: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    question: Mapped["Question"] = relationship("Question", back_populates="submissions")

    def __repr__(self) -> str:
        return f"<Submission id={self.id} question_id={self.question_id} result={self.result!r}>"
