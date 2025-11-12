.PHONY: backend-dev backend-test frontend-dev frontend-build lint format test setup

backend-dev:
	@cd backend/containers/api && uvicorn app.main:app --reload

backend-test:
	@cd backend/containers/api && pytest ../../tests -q

frontend-dev:
	@cd frontend && npm run dev

frontend-build:
	@cd frontend && npm run build

lint:
	@pre-commit run --all-files

format:
	@pre-commit run ruff-format black prettier --all-files

test: backend-test
	@cd frontend && npm run test

setup:
	@python -m pip install --upgrade pip && pip install pre-commit
	@pre-commit install
