# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Education Platform for software engineers. Provides quizzes and coding challenges across 7 domains: algorithms, data-structures, ml, deep-learning, cuda, system-design, mlops.

**Other sources of truth:**
- Product documentation: `CC_Doc/prods`
- Project management and task tracking: `CC_Doc/tasks`

**Source of truth for architecture:** `CC_Doc/prods/architecture.md`


## Monorepo Structure

```
/frontend     — Next.js + TypeScript + Tailwind CSS (deployed on Vercel)
/backend      — FastAPI + Python + SQLAlchemy (self-hosted)
docker-compose.yml  — local dev stack
```

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | Next.js (pure SPA — no API routes) + TypeScript + Tailwind CSS |
| Code Editor | Monaco Editor (`@monaco-editor/react`) |
| Backend | FastAPI + SQLAlchemy + Alembic |
| Database | PostgreSQL 16 |
| Code Sandbox | Judge0 (self-hosted, port 2358) |
| AI Hints | Claude API via FastAPI (`claude-sonnet-4-6`) |
| Auth | JWT (Phase 2 only) |

## Local Dev Stack

```bash
docker compose up   # starts backend (8000), db (5432), judge0 (2358), redis (6379)
# frontend runs separately:
cd frontend && npm run dev
```

Verify services:
```bash
curl localhost:8000/health
curl localhost:2358/languages
```

## Backend Commands

```bash
cd backend
uv run uvicorn main:app --reload      # dev server
uv run pytest                          # all tests
uv run pytest tests/test_quiz.py       # single test file
uv run ruff check .                    # lint
uv run alembic upgrade head            # apply migrations
uv run alembic revision --autogenerate -m "description"  # new migration
python seed.py                         # seed DB with sample questions
```

## Frontend Commands

```bash
cd frontend
npm run dev        # dev server
npm run build      # production build
npm run lint       # ESLint
npx vitest         # all tests
npx vitest run src/components/QuizPlayer.test.tsx  # single test
```

## Architecture Decisions

- **No Next.js API routes** — all data fetched from FastAPI backend via `NEXT_PUBLIC_API_URL`
- **Judge0 integration** — FastAPI proxies code submissions to Judge0, compares stdout against expected test case output, returns pass/fail per test case
- **AI hints are conceptual only** — the `/hint` endpoint system prompt must never reveal full answers or working code
- **Phase 1 has no auth** — `user_id` is nullable in Submission model; auth added in Phase 2

## API Endpoints

**Quiz:** `GET /quiz/{topic}`, `GET /quiz/{topic}/{id}`, `POST /quiz/{topic}/{id}/submit`

**Code:** `GET /code/{topic}/{id}`, `POST /code/{topic}/{id}/submit`

**Hint:** `POST /hint` — body: `{ question_id, topic, user_code? }`

**Auth (Phase 2):** `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`

**Progress (Phase 2):** `GET /progress/{user_id}`, `GET /progress/{user_id}/{topic}`

## Valid Topic Slugs

`algorithms` | `data-structures` | `ml` | `deep-learning` | `cuda` | `system-design` | `mlops`

## GitHub Issues

All work is tracked as GitHub issues at `ai-edu-2025/web`. Issues use labels `priority:high/medium/low` and `phase:1/2/3`, with milestones Phase 1/2/3.

Phase 1 focuses on: infrastructure (#1–#6), backend quiz/code/hint (#7–#11), frontend components (#12–#18).

## Daily Task Docs

All task planning files go under `CC_Doc/tasks/YYYY-MM-DD/`:

```
CC_Doc/tasks/
└── YYYY-MM-DD/
    ├── todos.md           ← prioritized task list for the day
    ├── execute_graph.md   ← Mermaid DAG + status table
    └── <task-id>.md       ← per-task detail file (one per issue)
```

When running `/daily-task`, always use `CC_Doc/tasks/$(date +%Y-%m-%d)/` as the working directory.
