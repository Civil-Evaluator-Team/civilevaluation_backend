# Civil Evaluator — Discussion & Parallel Work

This folder coordinates two independent ChatGPT work streams. It is a planning and hand-off area; it does not create autonomous agents or run tasks by itself.

## Shared objective

Make the existing Civil Evaluator workspace run reliably while preserving its architecture, data, current branch, and existing user work.

## ChatGPT One — Backend & Infrastructure

- Inspect the existing FastAPI backend, PostgreSQL models/migrations, Firebase Admin integration, configuration, and API routes.
- Fix backend startup, configuration validation, database connectivity/migrations, API errors, and backend tests.
- Never expose, copy, or commit `.env`, service-account JSON, tokens, passwords, or other secrets.
- Use Alembic for schema changes; back up before any risky database operation.
- Record every change, command, test result, and remaining blocker in `CHATGPT_ONE.md`.

## ChatGPT Two — Frontend & Integration

- Inspect the existing React + TypeScript + Vite frontend and its API/Firebase integration.
- Fix frontend startup/build, routing, authentication flow, API integration, loading/error states, and responsive UI.
- Do not invent Firebase credentials or bypass backend authorization.
- Record every change, command, test result, and remaining blocker in `CHATGPT_TWO.md`.

## Coordination rules

1. Read this README and both work logs before making changes.
2. Do not have both work streams edit the same file at the same time. Agree file ownership in `TASK_BOARD.md` first.
3. Preserve the current Git branch and all existing user changes. Do not reset, clean, force-push, or overwrite user data.
4. Keep frontend and backend configuration separate. Use local secret files only; commit safe `.env.example` templates, never real credentials.
5. Each stream must run its relevant tests and report exact commands and outcomes.
6. The integration owner verifies the complete flow: frontend -> Firebase sign-in -> FastAPI token verification -> organization/dashboard APIs -> PostgreSQL.
7. Do not claim the app is fully running until startup checks and the available end-to-end checks pass. Clearly list any missing credentials or external setup.

## Current known blockers

- Frontend `VITE_FIREBASE_*` configuration is absent in the current workspace.
- Backend Firebase Admin credentials and storage bucket configuration are not present in the current workspace.
- Authenticated browser end-to-end verification is still outstanding.
- Phase 2 still needs project editing, member assignments/access enforcement, milestones, activity feed, quick actions, and complete dashboard navigation.

See `TASK_BOARD.md` for assignments and status.