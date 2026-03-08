# Task: Dockerfile for FastAPI backend

**ID**: gh-5-dockerfile
**Priority**: 🔴 High
**Source**: github#5 | https://github.com/ai-edu-2025/web/issues/5
**Depends on**: gh-1-scaffold
**Estimated effort**: S
**Status**: ✅ done
**Started**: 2026-03-07
**Completed**: 2026-03-07

---

## Description
Created a multi-stage Dockerfile for the FastAPI backend using python:3.12-slim. Stage 1 (builder) installs uv and runs `uv sync --frozen --no-dev` to install production dependencies into `/app/.venv`. Stage 2 (runtime) copies the venv and app source, creates a non-root `appuser`, adds a curl-based healthcheck on `/health`, and runs uvicorn on port 8000. Also added a `.dockerignore` to exclude unnecessary files from the build context, and a `.env.example` template with all required environment variables.

---

## Outcome
- `backend/Dockerfile` — multi-stage build (builder + runtime stages)
- `backend/.dockerignore` — excludes `.venv/`, `__pycache__/`, `*.pyc`, `.env`, `tests/`, `.git/`
- `backend/.env.example` — template with `DATABASE_URL`, `JUDGE0_URL`, `ANTHROPIC_API_KEY`, `SECRET_KEY`
