# Task: GitHub Actions CI pipeline (lint + test frontend & backend)

**ID**: gh-3-ci
**Priority**: 🟡 Medium
**Source**: github#3 | https://github.com/ai-edu-2025/web/issues/3
**Depends on**: gh-1-scaffold
**Estimated effort**: M
**Status**: ✅ done
**Started**: 2026-03-07
**Completed**: 2026-03-07

---

## Description
Created a GitHub Actions CI workflow (`.github/workflows/ci.yml`) that runs on push and pull_request to `main`. The pipeline has four jobs running in parallel:

- **lint-frontend**: Sets up Node 20 with npm cache keyed on `frontend/package-lock.json`, runs `npm ci`, `npm run lint` (ESLint), and `npx tsc --noEmit` for type checking.
- **test-frontend**: Same Node 20 + npm ci setup, then runs `npx vitest run`.
- **lint-backend**: Installs `uv` via `astral-sh/setup-uv@v4` with caching enabled, runs `uv sync --frozen`, then `uv run ruff check .`.
- **test-backend**: Same uv setup, spins up a `postgres:16` service container with a `pg_isready` health check, injects the required environment variables (`DATABASE_URL`, `JUDGE0_URL`, `ANTHROPIC_API_KEY`, `SECRET_KEY`), and runs `uv run pytest`.

Frontend jobs use `working-directory: frontend`; backend jobs use `working-directory: backend`.

---

## Outcome
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/.github/workflows/ci.yml` — GitHub Actions CI workflow
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/CC_Doc/tasks/2026-03-07/gh-3-ci.md` — this task record
