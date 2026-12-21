# Local-only testing setup

Firebase Authentication and Firebase Storage are intentionally disabled for the current testing phase.

## Authentication

- Signup: full name, email, password, and organization name.
- Login: email and password only.
- FastAPI verifies local credentials and issues a signed bearer token.
- Passwords are stored as scrypt hashes in SQLite; plain-text passwords are never stored.
- Set `LOCAL_AUTH_SECRET` in the backend `.env` to a long random value. If it is absent, the backend uses `SECRET_KEY` as a local fallback.

## Data and files

- SQLite database: `database/civil_evaluator.db`
- Uploaded documents and generated reports: `local_storage/`
- Both remain on the local machine and are excluded from Git.

## Run locally

Backend, from the repository root:

```bash
.venv/bin/uvicorn main:app --reload --port 8001
```

Frontend, from `frontend/`:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1 npm run dev -- --port 5175
```

Open `http://127.0.0.1:5175`.

This local authentication implementation is for development/testing only. Before exposing the application to a network or deploying it, configure a production-grade secret, HTTPS, secure session handling, backups, and account recovery.