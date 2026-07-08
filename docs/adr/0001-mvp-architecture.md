# ADR 0001: MVP Architecture

## Status

Accepted for MVP scaffold.

## Context

The product is a WeChat ecosystem Mahjong-themed elimination game. The game
loop depends on daily levels, a limited slot buffer, three-of-a-kind
elimination, ad-powered props, server-side replay verification, rankings, and
share/report card growth. The highest risks are hardcoded gameplay constants,
front-end-only trust, mutable published levels, and replay data loss.

## Decision

Use a monorepo with these deployable units and packages:

- `apps/game`: WeChat mini game, TypeScript + Canvas/WebGL.
- `apps/admin`: operations admin, Vite + Vue 3 + TypeScript + Element Plus + Pinia.
- `services/api`: FastAPI modular monolith with Pydantic v2, SQLModel, PostgreSQL, and Redis.
- `services/worker`: async workers for solver, replay verification, leaderboard, events, and reports.
- `packages/contracts`: backend-exported JSON Schema and generated TypeScript DTOs.
- `packages/rule-fixtures`: golden fixtures shared by Python and TypeScript rule tests.

The API registers feature routers only. Business behavior stays inside module
services and repositories. External systems are accessed through port
interfaces, never directly from business services.

## Red Lines

- Levels, slot capacity, match count, props, ad caps, risk thresholds, states,
  and share copy are configuration-driven.
- Public rankings accept only server-replayed `verified=true` records.
- Published level versions are immutable; rollout and rollback only switch
  active versions.
- Replay paths preserve `tile_id`, `layer`, `x`, `y`, `type`, and `slot_hash`.

## Open Product Decisions

All unresolved product decisions must keep a `config_placeholder` so later
tasks can wire runtime configuration instead of hardcoding values.

See `docs/decision-log.md` for the current eight MVP decisions.
