# RoboCopilot-X — top-level developer commands

PY      ?= python3
PNPM    ?= pnpm
DOCKER  ?= docker
COMPOSE ?= docker compose

.PHONY: help setup setup-backend setup-frontend dev dev-backend dev-frontend \
        lint lint-backend lint-frontend test test-backend test-frontend \
        build up down logs clean

help:
	@echo "RoboCopilot-X — make targets"
	@echo "  setup            Install backend + frontend dependencies"
	@echo "  dev              Run backend & frontend concurrently (requires GNU parallel or tmux)"
	@echo "  dev-backend      Run FastAPI with autoreload"
	@echo "  dev-frontend     Run Next.js dev server"
	@echo "  lint             Lint backend + frontend"
	@echo "  test             Run all tests"
	@echo "  up / down        docker compose up / down"
	@echo "  clean            Remove caches, build artifacts"

setup: setup-backend setup-frontend
setup-backend:
	cd backend && $(PY) -m pip install -e ".[dev]"
setup-frontend:
	cd frontend && $(PNPM) install --frozen-lockfile || $(PNPM) install

dev-backend:
	cd backend && uvicorn robocopilot.main:app --reload --host 0.0.0.0 --port 8000
dev-frontend:
	cd frontend && $(PNPM) dev
dev:
	@echo "Use two terminals or run 'make up'. For convenience:"
	@$(MAKE) -j 2 dev-backend dev-frontend

lint-backend:
	cd backend && ruff check . && black --check . && mypy robocopilot
lint-frontend:
	cd frontend && $(PNPM) lint
lint: lint-backend lint-frontend

test-backend:
	cd backend && pytest -q
test-frontend:
	cd frontend && $(PNPM) test --if-present
test: test-backend test-frontend

up:    ; $(COMPOSE) up --build
down:  ; $(COMPOSE) down
logs:  ; $(COMPOSE) logs -f --tail=200
build: ; $(COMPOSE) build

clean:
	find . -type d \( -name __pycache__ -o -name .pytest_cache -o -name .mypy_cache -o -name .ruff_cache \) -exec rm -rf {} +
	cd frontend && rm -rf .next node_modules/.cache || true