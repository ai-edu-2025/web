.PHONY: dev-frontend dev-backend dev lint test seed

dev-frontend:
	cd frontend && npm run dev

dev-backend:
	cd backend && uv run uvicorn main:app --reload

lint:
	cd frontend && npm run lint
	cd backend && uv run ruff check .

test:
	cd frontend && npx vitest run
	cd backend && uv run pytest

seed:
	cd backend && uv run python seed.py

migrate:
	cd backend && uv run alembic upgrade head
