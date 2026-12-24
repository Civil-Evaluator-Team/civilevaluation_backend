# Civil Evaluator backend migration

The existing FastAPI backend has been copied into `backend/` so the Stitch-exported UI screens at the project root remain untouched.

## Layout
- `backend/main.py` — FastAPI application entry point
- `backend/routes/`, `models/`, `schemas/`, `services/`, `database/` — backend application layers
- `backend/migrations/` — Alembic migrations
- `backend/tests/` — backend tests
- `backend/frontend/` — previous React/Vite frontend retained as a reference during Stitch UI integration
- `*_civil_evaluator/` — original Stitch screen exports; not overwritten

## Migration safety
- This was a copy, not a move. The original `D:\Civil_Evaluator_Backend\civilevaluation_backend` remains intact.
- `.git/`, virtual environments, caches, `secrets/`, `.env`, and Python bytecode were excluded.
- `.env.example` files were retained. Create/configure local environment files separately; never copy credentials into the UI project or commit them.
- The backend has not yet been wired to the Stitch HTML screens. UI integration, API URL configuration, and end-to-end verification are separate next steps.

## Run the backend (from this folder)
1. Open a terminal in `backend/`.
2. Create and activate a Python virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Configure `backend/.env` using `backend/.env.example` and the Firebase setup guide in `backend/docs/FIREBASE_SETUP.md`.
5. Configure PostgreSQL and run `alembic upgrade head`.
6. Start the API with `uvicorn main:app --reload`.

Do not copy service-account JSON keys or production `.env` files into source control.

## Frontend integration
The active React application is now in the sibling rontend/ directory. The original exported Stitch screens are preserved in rontend/public/stitch/; see the root README.md and INTEGRATION_STATUS.md for setup and verification details.
