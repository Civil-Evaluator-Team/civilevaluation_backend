# Live frontend-to-backend integration tests

The regular Playwright suite uses mocked API responses for fast, deterministic UI checks:

```bash
cd frontend
npm run test:e2e
```

For a real browser-to-FastAPI-to-SQLite check, run:

```bash
cd frontend
npm run test:e2e:live
```

The live configuration starts a separate FastAPI process on port `8003` and a Vite server on port `5183`. Vite proxies API requests to that isolated backend. The backend uses `database/civil_evaluator_live_e2e.db` and `database/civil_evaluator_live_e2e_storage/`, both ignored by Git and separate from the normal development database and file storage.

Before the isolated backend starts, the live test command removes only the dedicated live-test database, its SQLite WAL/SHM sidecar files, and its dedicated test storage folder. Never change these paths to the active development database or storage folder. The live test verifies account signup, organization creation and switching, project persistence across reloads, cross-organization access denial, viewer read access, and viewer project-write denial.

The live test also exercises property, building and floor creation; measurement and rate-analysis persistence; inspection observations; PDF document upload/download; valuation; and report generation, download and issue. It is intentionally separate from the default Playwright suite so ordinary UI tests do not require a running backend or alter persistent development data.