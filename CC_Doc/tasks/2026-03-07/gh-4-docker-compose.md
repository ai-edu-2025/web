# Task: docker-compose for local dev: FastAPI + PostgreSQL + Judge0

**ID**: gh-4-docker-compose
**Priority**: 🔴 High
**Source**: github#4 | https://github.com/ai-edu-2025/web/issues/4
**Depends on**: gh-2-db-models, gh-5-dockerfile
**Estimated effort**: S
**Status**: ✅ done
**Started**: 2026-03-07
**Completed**: 2026-03-07

---

## Description

Created a full local development environment using Docker Compose, wiring together five services: the FastAPI backend, PostgreSQL (for the application database), Judge0 (code execution engine with a dedicated workers container), and Redis (used by Judge0 as a queue). The backend service mounts the source directory as a volume and runs uvicorn with `--reload` for live-reload during development. Health checks on `db` and `redis` ensure dependent services only start once those are ready. Judge0 runs in privileged mode as required by its sandbox. A shared `aiedu-network` bridge network connects all services.

---

## Outcome

- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/docker-compose.yml` — defines all five services (`backend`, `db`, `judge0`, `judge0-workers`, `redis`), named volume `db_data`, and bridge network `aiedu-network`
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/judge0.conf` — Judge0 environment config pointing Redis and Postgres to the compose service names
- `/Users/ymliu/Documents/liushmh/2026/ai-edu/web/backend/.env` — backend environment file with docker-compose service hostnames filled in
