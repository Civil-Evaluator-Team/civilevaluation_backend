# Firebase setup for Civil Evaluator

The application code is integrated, but it needs configuration from the Firebase project that owns your users.

## A. Firebase Console setup

1. Open Firebase Console and select the Civil Evaluator Firebase project (or create one).
2. Open **Build → Authentication → Sign-in method**.
3. Enable **Email/Password**. Keep email verification enabled in the application flow.
4. Open **Project settings → General → Your apps** and register a **Web app** if one is not already registered.
5. Copy the Web App configuration values: `apiKey`, `authDomain`, `projectId`, and `appId`.
6. In **Authentication → Settings → Authorized domains**, ensure `localhost` and the production web domain are present.

## B. Configure the React web app

From the repository root, copy the example file:

```powershell
Copy-Item frontend/.env.example frontend/.env
```

Edit `frontend/.env` and fill these values from the Firebase Web App config:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
VITE_FIREBASE_API_KEY=your-api-key
VITE_FIREBASE_AUTH_DOMAIN=your-project-id.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_APP_ID=your-app-id
```

These are Firebase web-client configuration values. The API key is not an Admin SDK credential. Keep Firebase Authentication authorized domains and API restrictions configured appropriately for production.

## C. Configure the FastAPI Admin SDK

1. In Firebase Console open **Project settings → Service accounts**.
2. Generate a new private key for the Firebase Admin SDK.
3. Save the downloaded JSON file locally as `secrets/firebase-service-account.json` inside the backend repository. The `secrets/` directory is git-ignored.
4. Enable Firebase Storage for the project and copy the bucket name from the Storage page.
5. Grant the service account permission to create, read, and delete objects in that bucket (least privilege; for development, Storage Object Admin scoped to the bucket).
6. Add these settings to the backend `.env` file:

```dotenv
FIREBASE_SERVICE_ACCOUNT_PATH=./secrets/firebase-service-account.json
FIREBASE_STORAGE_BUCKET=your-project-id.firebasestorage.app
FRONTEND_ORIGIN=http://localhost:5173,http://127.0.0.1:5173
```

Never paste the service-account JSON into chat, commit it, or place it in `frontend/`.

## D. Start and verify locally

Terminal 1 — backend, from repository root:

```powershell
.venv-1\Scripts\Activate.ps1
uvicorn main:app --reload
```

Terminal 2 — web app:

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`. Register an account, verify the email from the Firebase email, return to the app, then create the organization. The browser sends Firebase ID tokens to FastAPI; the Admin SDK verifies them before PostgreSQL profile synchronization.

## E. Required secrets and environment separation

- `frontend/.env`: Firebase web app config and API base URL only.
- backend `.env`: database URL, Admin SDK credential path, allowed frontend origins.
- `secrets/firebase-service-account.json`: private Admin SDK credential; never commit or share.
- Use separate Firebase projects and databases for development, staging, and production.