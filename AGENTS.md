# AGENTS.md

## Project overview
This repository is the RedOps AI platform: a security-analysis tool for authorized lab environments. It combines a FastAPI backend, a React + Vite frontend, SQLite/SQLAlchemy persistence, rule-driven finding logic, AI analysis flows, and presentation/report generation.

Use this project only in authorized educational or lab contexts. Do not introduce features for malware, credential theft, brute-force automation, persistence, evasion, or other harmful capabilities.

## Repository map
- `backend/` — FastAPI app, SQLAlchemy models, services, security rules, AI integrations, and API routers.
- `frontend/` — Vite React app and UI.
- `docs/` — architecture and stage-by-stage design docs. Read these before making broad changes.
- `tests/` — pytest coverage for backend behavior and stage-based features.
- `sample-data/` — sample XML and lab data for offline demos/tests.

## Essential commands
- **Unified dev server (starts both backend + frontend concurrently):**
  - `npm run dev`
- Backend only dev server:
  - `set PYTHONPATH=backend` then `python -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload` (or `npm run dev:backend`)
- Frontend only dev server:
  - `cd frontend && npm run dev` (or `npm run dev:frontend`)
- Full frontend build:
  - `npm run build`
- Test suite:
  - `python -m pytest -o pythonpath=backend tests/` (or `npm test`)

## Project conventions
- Prefer the existing layered architecture: API routes -> services -> rules -> models.
- Keep changes aligned with the staged implementation described in the docs and README.
- Favor small, focused edits over broad refactors.
- Preserve the lab-safe guardrails: explicit authorization checks, safe scanning patterns, and validated AI prompt handling.
- For UI work, match the current Vite + React + Tailwind patterns already used in `frontend/src`.
- For backend work, keep FastAPI route logic thin and push business logic into services and rule engines.

## Documentation to consult first
- [README.md](README.md) — quickstart, safety scope, and project overview.
- [docs/STAGE-1.md](docs/STAGE-1.md) through [docs/STAGE-7.md](docs/STAGE-7.md) — stage-by-stage architecture details.
- [docs/BUG-FIX-REPORT.md](docs/BUG-FIX-REPORT.md) and related audit docs for known issues and conventions.

## Working rules for AI agents
- Do not guess around undocumented behavior when a relevant doc exists.
- Prefer existing naming conventions and patterns over creating new architectural layers.
- If a change affects risk logic, AI analysis, or scanning behavior, inspect the related service and tests before editing.
- When a change impacts reports, presentation mode, or MITRE mappings, verify the relevant stage docs and tests as well.
- Keep user-facing text and developer instructions aligned with the project’s authorized-lab scope.

## Safe default posture
- Treat target-scanning behavior as sensitive and restricted.
- Use sample data and approved lab targets for local validation.
- Avoid adding generic exploit or offensive tooling; this repo is intentionally constrained to educational security workflows.
