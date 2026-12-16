import json
import os
from functools import lru_cache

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
            certificate = credentials.Certificate(service_account_path)
        else:
            raise RuntimeError("Configure FIREBASE_SERVICE_ACCOUNT_PATH or FIREBASE_SERVICE_ACCOUNT_JSON")
        return firebase_admin.initialize_app(certificate)


def verify_firebase_id_token(id_token: str) -> dict:
    try:
        app = _get_firebase_app()
        return auth.verify_id_token(id_token, app=app, check_revoked=True)
    except RuntimeError:
        raise HTTPException(status_code=503, detail="Firebase Admin is not configured")
    except Exception:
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