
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
- PostgreSQL
- Firebase Authentication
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

Copy `.env.example` to `.env` and set `DATABASE_URL`. Configure Firebase Admin credentials using `FIREBASE_SERVICE_ACCOUNT_PATH` pointing to a service-account JSON file stored outside source control. Never put this private file in the frontend folder or commit it.

### 5. Apply database migrations

```powershell
.venv\Scripts\alembic.exe upgrade head
```

Review the migration before applying it to any database containing important data. Back up the database first.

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

Set the Firebase Web App values in `frontend/.env` and set `VITE_API_BASE_URL` to the backend API URL. In Firebase Console, enable Authentication → Email/Password and register a Web App to obtain its client configuration. The API key and app identifiers belong in the frontend env file; the Firebase Admin service-account JSON belongs only on the backend.

Start the web app:

```powershell
npm run dev
```

The default frontend URL is `http://localhost:5173`.

## API Documentation

When the server is running, visit:

http://127.0.0.1:8000/docs

## Current API routes

- `GET /api/v1/auth/me` — verify Firebase bearer token and synchronize the signed-in user profile.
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
- `POST /api/v1/organizations/{organization_id}/documents` — upload a private PDF/image document to Firebase Storage.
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

The former manual password registration API has been removed. Firebase is the credential provider; PostgreSQL stores application profiles and organization data.

## Contributors

- Ritul
- Ayush

## License

See the LICENSE file.
