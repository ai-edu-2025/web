# Todo List — 2026-03-07

## 🔴 Critical / High

- [x] **[gh-1-scaffold]** Project scaffold: Next.js SPA + FastAPI monorepo *(effort: M)* — ✅ 2026-03-07
  - Source: github#1 | https://github.com/ai-edu-2025/web/issues/1
  - Depends on: —
  - Notes: Foundation for all other work. Creates `/frontend` (Next.js) and `/backend` (FastAPI) directories with base config.

- [x] **[gh-2-db-models]** PostgreSQL schema + SQLAlchemy models (Question, Submission) *(effort: M)* — ✅ 2026-03-07
  - Source: github#2 | https://github.com/ai-edu-2025/web/issues/2
  - Depends on: gh-1-scaffold
  - Notes: Question and Submission models, Alembic migrations, DB connection config.

- [x] **[gh-5-dockerfile]** Dockerfile for FastAPI backend *(effort: S)* — ✅ 2026-03-07
  - Source: github#5 | https://github.com/ai-edu-2025/web/issues/5
  - Depends on: gh-1-scaffold
  - Notes: Multi-stage build, uvicorn, non-root user, health check.

- [x] **[gh-4-docker-compose]** docker-compose for local dev: FastAPI + PostgreSQL + Judge0 *(effort: S)* — ✅ 2026-03-07
  - Source: github#4 | https://github.com/ai-edu-2025/web/issues/4
  - Depends on: gh-2-db-models, gh-5-dockerfile
  - Notes: Services: backend (8000), db (5432), judge0 (2358), judge0-workers, redis (6379).

## 🟡 Medium

- [x] **[gh-3-ci]** GitHub Actions CI pipeline (lint + test frontend & backend) *(effort: M)* — ✅ 2026-03-07
  - Source: github#3 | https://github.com/ai-edu-2025/web/issues/3
  - Depends on: gh-1-scaffold
  - Notes: Frontend: ESLint + TS check + Vitest. Backend: ruff + pytest. Dep caching.

---
*Generated: 2026-03-07 | Total tasks: 5*
