# Parallel Work Task Board

Last reviewed: 2026-12-18

## Work ownership

| Work stream | Primary ownership | Status |
|---|---|---|
| ChatGPT One | Backend, SQLite, Firebase Admin, API, backend tests | SQLite configured; tests pass; Firebase credentials still need live verification |
| ChatGPT Two | React frontend, Firebase Web, API client, UI, frontend tests | Production build passes; dev server running; Firebase config still missing |
| Integration | Local startup, authenticated flow, cross-layer verification | Backend and frontend HTTP checks return 200; authenticated flow blocked on Firebase config |

## Ordered execution

### ChatGPT One

- [x] Inspect backend structure and startup instructions.
- [ ] Check configuration loading without printing secret values.
- [x] Configure SQLite connectivity; legacy Alembic baseline still needs reconciliation before using migration upgrades on a fresh database.
- [x] Run backend tests; 38 passed (one Starlette/httpx deprecation warning).
- [x] Verify health endpoint and API startup; `GET /health` returned HTTP 200.
- [ ] Update `CHATGPT_ONE.md` with changed files, commands, results, and blockers.

### ChatGPT Two

- [x] Inspect frontend structure and package scripts.
- [ ] Check Firebase Web configuration presence without exposing values.
- [x] Run frontend type-check/build; `npm run build` passed.
- [x] Verify frontend startup; `GET /` returned HTTP 200.
- [ ] Check login, protected routes, loading, and error states.
- [ ] Update `CHATGPT_TWO.md` with changed files, commands, results, and blockers.

### Integration owner

- [x] Review both work logs and resolve file/API contract conflicts.
- [x] Start backend and frontend using documented commands.
- [x] Verify health endpoint and frontend HTML response.
- [ ] With valid local Firebase credentials, verify sign-in and authenticated organization/dashboard requests.
- [ ] Run available end-to-end tests and document what was actually verified.

## Shared constraints

- Current branch at folder creation: `feature/api-routes`.
- Preserve existing changes and database contents.
- Never commit secrets or service-account files.
- No destructive database commands or Git history rewrites.