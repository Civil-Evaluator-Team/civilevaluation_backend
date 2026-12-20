# Integration status — 17 December 2026

## Delivered
- Migrated the backend source into `backend/` without moving or deleting the original source workspace.
- Created the active React + TypeScript + Vite application in `frontend/` from the existing authenticated React workflows.
- Preserved all 33 Stitch-exported HTML screens in `frontend/public/stitch/`; added a screen-reference index at `/stitch/`.
- Applied the Stitch design-system palette, typography, surface, spacing and responsive navigation tokens to the React workspace.
- Connected the frontend API client to `/api/v1` through a Vite proxy targeting `http://127.0.0.1:8000`.
- Wired workspace navigation to the working project, property/building, measurement, inspection, document, valuation, report, team and settings sections.
- Added Firebase Web App environment template and `.gitignore` protection for local credentials, dependencies and generated output.

## Verification
- Frontend TypeScript + Vite production build: passed.
- Playwright smoke test: passed; sign-in screen renders, no browser console/page errors, mobile viewport has no horizontal overflow.
- All 33 preserved Stitch screen URLs return HTTP 200.
- Frontend-to-backend development proxy reaches FastAPI; unauthenticated organization API request correctly returns HTTP 401.
- Migrated backend tests: 38 passed using an isolated in-memory SQLite test database. One existing Starlette/httpx deprecation warning remains.
- Backend health endpoint on port 8000 returns HTTP 200.

## Remaining configuration required for live login
- `frontend/.env` is intentionally not created with fake credentials. Copy `.env.example` to `.env` and fill in the Firebase Web App values from Firebase Console → Project settings → Your apps.
- The sign-in button remains disabled until the required Firebase Web App settings are present.
- The migrated `backend/` intentionally excludes `.env`, service-account keys, and virtual environments. Configure its local `.env` separately before running that copied backend independently.

## Run
- Frontend: from `frontend/`, run `npm run dev`; open `http://127.0.0.1:5180`.
- Backend: from `backend/`, configure `.env`, then follow the run steps in the root `README.md`.

## Scope note
The existing backend-connected React workflows are active in the app shell. The 33 Stitch HTML exports are preserved and previewable as references; they have not all been individually rebuilt as separate routed React components yet.
