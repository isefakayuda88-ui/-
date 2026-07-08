# Mahjong Hule

`Mahjong Hule` is a monorepo for a WeChat mini game, an operations admin app,
shared contracts, the FastAPI backend, and async workers.

## Workspace Layout

```text
apps/
  admin/             # Vite + Vue 3 + TypeScript + Element Plus + Pinia
  game/              # WeChat mini game, TypeScript + Canvas/WebGL
packages/
  contracts/         # Shared DTOs and generated JSON Schema / TypeScript types
  rule-fixtures/     # Golden fixtures for rule engine and replay tests
services/
  api/               # FastAPI + Pydantic v2 + SQLModel backend
  worker/            # Replay, leaderboard, event, report, and solver workers
tests/               # Repository-level smoke tests
```

## Development Baseline

- Node.js 20+ and pnpm 9+
- Python 3.11+
- PostgreSQL, Redis, and local infrastructure will be introduced in later tasks

## Task 1.1 Verification

```bash
pnpm install
pnpm format:check
pnpm lint:ts
pnpm test:ts
python -m pip install -r requirements-dev.txt
python scripts/export_contracts.py
python scripts/export_openapi_snapshot.py
python -m alembic upgrade head
python -m ruff check .
python -m pytest
```

Business rules, level data, slot capacity, match count, props, ad frequency,
risk thresholds, states, and share copy must stay configuration-driven.
