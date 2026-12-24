
# Civil Evaluator

Organization-based property and building evaluation platform. The repository currently contains the FastAPI backend and a React web frontend. A Flutter client can be added later against the same API.

## Project Status

Currently under development.

## Technology Stack

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- Alembic
- Pydantic
- SQLite (Python built-in database engine)
- Local email/password authentication (FastAPI)
- SQLite-backed local data storage and local filesystem uploads
- React + TypeScript + Vite web frontend

## Project Structure

```text
civilevaluation_backend/
├── config/
├── docs/
├── frontend/
├── migrations/
├── database/
├── models/
├── routes/
├── server/
├── services/
├── tests/
├── utils/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── alembic.ini
├── README.md
└── LICENSE
```

## Backend setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd civilevaluation_backend
```

### 2. Create a virtual environment

Mac/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure local environment

Copy `.env.example` to `.env`. The backend automatically creates and uses `database/civil_evaluator.db`; no PostgreSQL server, database password, or `DATABASE_URL` is required. Set `LOCAL_AUTH_SECRET` in `.env` to a long random value. User accounts and application records are stored in the local SQLite database; uploaded documents and generated PDFs are stored under `local_storage/`.

### 5. Initialize the database

The FastAPI backend creates any missing SQLite tables automatically at startup from the SQLAlchemy models. The local database file is `database/civil_evaluator.db`.

### 6. Run the backend

```bash
uvicorn main:app --reload
```

## Web frontend setup

```powershell
cd frontend
npm install
Copy-Item .env.example .env
```

Set `VITE_API_BASE_URL` to the backend API URL in `frontend/.env` if it differs from the default. No Firebase project or external authentication configuration is needed for local testing.

Start the web app:

```powershell
npm run dev
```

The default frontend URL is `http://localhost:5173`.

## API Documentation

When the server is running, visit:

http://127.0.0.1:8000/docs

## Current API routes

- `POST /api/v1/auth/signup` — create a local account and its first organization in one step.
- `POST /api/v1/auth/login` — authenticate a local email/password account and issue a signed session token.
- `GET /api/v1/auth/me` — return the current local user profile.
- `PATCH /api/v1/auth/me` — update the signed-in user's Civil Evaluator profile.
- `POST /api/v1/organizations` — create an organization; the creator becomes its owner.
- `GET /api/v1/organizations` — list organizations for the signed-in user.
- `PATCH /api/v1/organizations/{organization_id}` — update organization settings (owner/admin).
- `GET /api/v1/organizations/{organization_id}/dashboard` — organization-scoped project/property/building/inspection/valuation/report statistics.
- `GET /api/v1/organizations/{organization_id}/members` — list organization members (owner/admin).
- `POST /api/v1/organizations/{organization_id}/members` — add an already-registered user by email with a role.
- `PATCH /api/v1/organizations/{organization_id}/members/{member_id}` — update a member role (owner/admin restrictions apply).
- `DELETE /api/v1/organizations/{organization_id}/members/{member_id}` — revoke a member's organization access.
- `POST /api/v1/organizations/{organization_id}/projects` — create a project (owner/admin/project manager).
- `GET /api/v1/organizations/{organization_id}/projects` — list projects visible to an active organization member.
- `GET /api/v1/projects/{project_id}` — read a project after organization membership verification.
- `PATCH /api/v1/projects/{project_id}` — update a project (owner/admin/project manager).
- `DELETE /api/v1/projects/{project_id}` — archive a project (soft delete; owner/admin/project manager).
- `POST /api/v1/organizations/{organization_id}/properties` — create a property/land record and optional location.
- `GET /api/v1/organizations/{organization_id}/properties` — list organization properties (optional `project_id` filter).
- `POST /api/v1/properties/{property_id}/buildings` — add a building to a property.
- `GET /api/v1/properties/{property_id}/buildings` — list buildings on a property.
- `POST /api/v1/buildings/{building_id}/floors` — add a floor to a building.
- `GET /api/v1/buildings/{building_id}/floors` — list building floors.
- `POST /api/v1/measurements/calculate` — calculate a measurement without saving it.
- `POST /api/v1/organizations/{organization_id}/measurements` — calculate and save a measurement.
- `GET /api/v1/organizations/{organization_id}/measurements` — list saved measurements.
- `POST /api/v1/organizations/{organization_id}/inspections` — create a building/property inspection.
- `GET /api/v1/organizations/{organization_id}/inspections` — list inspections.
- `POST /api/v1/inspections/{inspection_id}/observations` — record a defect or condition observation.
- `GET /api/v1/inspections/{inspection_id}/observations` — list inspection observations.
- `POST /api/v1/organizations/{organization_id}/documents` — upload a private PDF/image document to local filesystem storage.
- `GET /api/v1/organizations/{organization_id}/documents` — list organization documents.
- `GET /api/v1/documents/{document_id}/download-url` — create a short-lived download URL.
- `POST /api/v1/organizations/{organization_id}/properties/{property_id}/valuations` — calculate and save a configured valuation.
- `GET /api/v1/organizations/{organization_id}/valuations` — list valuation records.
- `POST /api/v1/organizations/{organization_id}/costs` and `GET /api/v1/organizations/{organization_id}/costs` — manage costs.
- `POST /api/v1/organizations/{organization_id}/sales` and `GET /api/v1/organizations/{organization_id}/sales` — manage sale records and profit/loss.
- `POST /api/v1/organizations/{organization_id}/reports` and `GET /api/v1/organizations/{organization_id}/reports` — create and list report records.
- `PATCH /api/v1/reports/{report_id}` — revise a draft/generated report number; issued reports are immutable.
- `POST /api/v1/reports/{report_id}/generate` — generate and store a property evaluation PDF.
- `GET /api/v1/reports/{report_id}/download-url` — issue a short-lived private PDF download URL.
- `POST /api/v1/reports/{report_id}/issue` — issue a generated report (restricted to authorized organization roles).

Run backend tests with `python -m pytest -q`. Run the frontend production type-check/build with `cd frontend && npm run build`.

Firebase Authentication and Firebase Storage are not used in the local testing setup. Passwords are stored as scrypt hashes, signed local session tokens protect API requests, SQLite stores structured application data, and `local_storage/` stores uploaded files and generated PDFs. This setup is intended for local testing, not public production deployment.

## Contributors

- Ritul
- Ayush

## License

See the LICENSE file.
