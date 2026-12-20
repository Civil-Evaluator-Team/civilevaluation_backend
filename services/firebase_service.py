import json
import logging
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

# Load the backend project's .env independently of the process working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env", override=False)

import firebase_admin
from firebase_admin import auth, credentials, storage
from fastapi import HTTPException


@lru_cache(maxsize=1)
def _get_firebase_app():
    try:
        return firebase_admin.get_app()
    except ValueError:
        service_account_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
        service_account_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_PATH")
        if service_account_json:
            certificate = credentials.Certificate(json.loads(service_account_json))
        elif service_account_path:
            key_path = Path(service_account_path)
            if not key_path.is_absolute():
                key_path = PROJECT_ROOT / key_path
            if not key_path.is_file():
                # Fall back to the project standard local credential location.
                fallback_key_path = PROJECT_ROOT / "secrets" / "firebase-service-account.json"
                if fallback_key_path.is_file():
                    key_path = fallback_key_path
                else:
                    raise RuntimeError("Firebase Admin service-account file was not found")
            certificate = credentials.Certificate(str(key_path))
        else:
            raise RuntimeError("Configure FIREBASE_SERVICE_ACCOUNT_PATH or FIREBASE_SERVICE_ACCOUNT_JSON")
        return firebase_admin.initialize_app(certificate)


def verify_firebase_id_token(id_token: str) -> dict:
    # Keep Admin SDK initialization errors separate from token verification errors.
    # A RuntimeError raised while checking a token must not be reported as missing config.
    try:
        app = _get_firebase_app()
    except RuntimeError as exc:
        logging.exception("Firebase Admin initialization failed: %s", exc)
        raise HTTPException(status_code=503, detail="Firebase Admin is not configured")

    try:
        return auth.verify_id_token(id_token, app=app, check_revoked=True)
    except Exception as exc:
        # Log the exception type for diagnosis without ever logging the token.
        # Keep the public response generic so token details are not disclosed.
        logging.warning("Firebase ID token verification failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=401, detail="Invalid or expired Firebase ID token")


def get_firebase_storage_bucket():
    try:
        app = _get_firebase_app()
        bucket_name = os.getenv("FIREBASE_STORAGE_BUCKET")
        if not bucket_name:
            raise RuntimeError("FIREBASE_STORAGE_BUCKET is not configured")
        return storage.bucket(bucket_name, app=app)
    except RuntimeError:
        raise HTTPException(status_code=503, detail="Firebase Storage is not configured")