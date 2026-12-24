# Civil Evaluator — integrated web application

This frontend is the React + TypeScript + Vite application for the Stitch Civil Evaluator UI/UX project. The original Stitch HTML exports are preserved in `public/stitch/` and the design tokens are documented in `public/stitch/civil_evaluator_design_system.md`.

## Architecture

- `frontend/` — active React web application
- `backend/` — FastAPI API, SQLAlchemy models, Alembic migrations, tests and existing frontend reference
- `frontend/src/lib/firebase.ts` — Firebase Web Authentication initialization
- `frontend/src/lib/api.ts` — authenticated API client; sends Firebase ID tokens to FastAPI
- `frontend/src/App.tsx` — organization onboarding and operational modules
- `frontend/src/components/` — report, team and organization settings workflows
- `frontend/public/stitch/` — original exported Stitch screen references (not edited)

## Configure local environment

1. Copy `frontend/.env.example` to `frontend/.env`.
2. Fill in the Firebase Web App values from Firebase Console → Project settings → Your apps.
3. Set `VITE_API_BASE_URL` to the reachable FastAPI base URL (default `http://127.0.0.1:8000/api/v1`).
4. Configure the backend environment separately using `backend/.env.example`; set Firebase Admin credentials and PostgreSQL connection details there. Do not commit `.env` files or service-account JSON keys.
5. In Firebase Console → Authentication → Sign-in method, enable Email/Password and configure authorized domains for the frontend host.

## Run locally

Terminal 1 — API:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Configure backend/.env before starting; apply migrations when PostgreSQL is ready.
alembic upgrade head
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2 — frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5180`.

## Build and checks

```powershell
cd frontend
npm run build
```

The frontend includes Firebase sign-in, registration, email verification, password reset, organization setup, projects, properties, buildings/floors, measurements, inspections/observations, document upload/download, valuation, costs/sales, reports, team management and organization settings. Protected records are loaded from FastAPI; no mock business records are substituted when the API is unavailable.

## Known configuration dependency

Live authentication and protected data operations require the Firebase Web App configuration and backend Firebase Admin/PostgreSQL settings described above. This repository intentionally contains examples only, not credentials.

