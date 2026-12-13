.PHONY: install run test lint evals

install:
	uv sync

run:
	uv run uvicorn app.main:app --host 127.0.0.1 --port 8080

test:
	uv run pytest -q

lint:
	uv run ruff check .

evals:
	uv run python evals/run_evals.py --max-usd 1.0
