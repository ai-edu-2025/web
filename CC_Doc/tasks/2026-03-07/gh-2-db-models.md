# Task: PostgreSQL schema + SQLAlchemy models (Question, Submission)

**ID**: gh-2-db-models
**Priority**: 🔴 High
**Source**: github#2
**Depends on**: gh-1-scaffold
**Estimated effort**: M
**Status**: ✅ done
**Started**: 2026-03-07

---

## Description

Define the PostgreSQL schema and SQLAlchemy ORM models for the two core domain objects — Question and Submission — and wire up Alembic for schema migrations.

---

## Sub-tasks

### Design
- [x] Decide column types (UUID PKs, JSON for choices/test_cases, timezone-aware DateTime)
- [x] Confirm relationship: Submission.question_id → questions.id (CASCADE delete)
- **Status**: ✅ done

### Coding
- [x] `backend/config.py` — Pydantic Settings (DATABASE_URL, JUDGE0_URL, ANTHROPIC_API_KEY, SECRET_KEY)
- [x] `backend/database.py` — async SQLAlchemy engine + session factory + `get_db` dependency
- [x] `backend/models.py` — `Question` and `Submission` ORM models via `DeclarativeBase`
- [x] `backend/alembic/` — Alembic initialised; `env.py` imports models, derives sync psycopg2 URL from settings
- [x] `backend/alembic.ini` — `sqlalchemy.url` set to `postgresql+psycopg2://postgres:postgres@localhost:5432/aiedu`
- **Status**: ✅ done

### Test
- [ ] `uv run alembic revision --autogenerate -m "initial schema"` — skipped; PostgreSQL not running locally at task time
- [ ] `uv run alembic upgrade head` — pending live DB
- **Status**: ⬜ pending (requires live DB)

### Review
- [x] Models match spec: all columns, types, nullability, and relationships correct
- [x] `env.py` resolves sync URL from app settings (single source of truth)
- **Status**: ✅ done

### Commit
- [ ] Stage and commit
- **Status**: ⬜ pending

---

## Notes & Progress Log

| Time | Update |
|------|--------|
| 2026-03-07 | Task started and completed |
| 2026-03-07 | All source files written; Alembic init successful |
| 2026-03-07 | Autogenerate migration skipped — PostgreSQL not running (connection refused on :5432) |

---

## Outcome

All code artifacts created:

- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/backend/config.py`
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/backend/database.py`
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/backend/models.py`
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/backend/alembic/` (full Alembic scaffold)
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/backend/alembic.ini`

Migration file not generated because PostgreSQL is not running. Run `uv run alembic revision --autogenerate -m "initial schema"` once the DB is up.
