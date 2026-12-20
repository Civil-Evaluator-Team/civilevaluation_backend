# Firebase setup for Civil Evaluator

Firebase Authentication uses two separate credentials:

- **Web App configuration** in the frontend. This contains public browser settings such as the API key and app ID.
- **Firebase Admin service account** in the backend. This is a private credential and must never be sent to the browser or committed.

## 1. Firebase Console

1. Open Firebase Console and select the `civileva` project.
2. Go to **Build → Authentication → Sign-in method** and enable **Email/Password**.
3. Open **Project settings → General → Your apps** and select the registered Web app (or register one).
4. Copy the Web App `apiKey` and `appId`.
5. Under **Authentication → Settings → Authorized domains**, ensure `localhost` and your production domain are present.

## 2. Frontend configuration

From `stitch_civil_evaluator_ui_ux_system/frontend`, create a local `.env` file using `.env.example` as a template:

```dotenv
VITE_API_BASE_URL=/api/v1
VITE_FIREBASE_API_KEY=your-web-api-key
VITE_FIREBASE_AUTH_DOMAIN=civileva.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=civileva
VITE_FIREBASE_APP_ID=your-web-app-id
```

Replace the API key and app ID with the values shown for the Firebase Web app. These are public web configuration values, not Admin credentials. Restart Vite after changing the file.

## 3. Backend configuration

The backend reads its own `backend/.env` and service-account credential. The local backend configuration should include:

```dotenv
DATABASE_URL=your-existing-database-url
FIREBASE_SERVICE_ACCOUNT_PATH=./secrets/firebase-service-account.json
FRONTEND_ORIGIN=http://localhost:5180,http://127.0.0.1:5180
```

The private service-account JSON belongs at `backend/secrets/firebase-service-account.json`. It is git-ignored. Do not paste it into chat, commit it, or put it in the frontend.

## 4. Start locally

Terminal 1 — from `stitch_civil_evaluator_ui_ux_system/backend`:

```powershell
.venv-1\\Scripts\\Activate.ps1
uvicorn main:app --reload --port 8000
```

Terminal 2 — from `stitch_civil_evaluator_ui_ux_system/frontend`:

```powershell
npm install
npm run dev
```

Open `http://localhost:5180`.

## 5. Current authentication flow

1. Register with email and password.
2. Civil Evaluator sends an email verification link through Firebase.
3. Verify the email, then sign in.
4. The frontend obtains a Firebase ID token from the Firebase client SDK and sends it as a Bearer token to FastAPI.
5. FastAPI verifies the token with Firebase Admin and synchronizes the local user profile.
6. The frontend loads the user's organizations. If none exist, it presents organization setup; creating one makes the signed-in user its owner.

The frontend requires the Firebase Web App API key and app ID. The backend service-account file alone cannot complete browser authentication.

## 6. Verification and security

- `GET /api/v1/auth/me` requires a verified Firebase ID token.
- `GET /api/v1/organizations` lists only organizations where the user is an active member.
- `POST /api/v1/organizations` creates an organization and assigns the creator the owner role.
- Keep frontend and backend secrets separate. Use separate Firebase projects and databases for development, staging, and production.
