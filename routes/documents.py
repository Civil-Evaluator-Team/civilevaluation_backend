import hashlib
import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from database.database import get_db
from models.document import Document
from models.organization import OrganizationMember
from models.project import Project
from models.property import Property
from models.user import User
from routes.auth import get_current_user
from routes.properties import WRITE_ROLES
from schemas.document import DocumentDownloadResponse, DocumentResponse
from services.firebase_service import get_firebase_storage_bucket

router = APIRouter()
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
ALLOWED_MIME_TYPES = {"application/pdf", "image/jpeg", "image/png", "image/webp"}


def _validate_file_signature(content: bytes, mime_type: str) -> bool:
    """Reject files whose bytes do not match their declared content type."""
    signatures = {
        "application/pdf": lambda data: data.startswith(b"%PDF-"),
        "image/jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
        "image/png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/webp": lambda data: len(data) >= 12 and data.startswith(b"RIFF") and data[8:12] == b"WEBP",
    }
    validator = signatures.get(mime_type)
    return bool(validator and validator(content))


def _require_member(db: Session, organization_id: int, user_id: int):
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user_id, status="active"
    ).first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return membership


@router.post("/organizations/{organization_id}/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    organization_id: int,
    file: UploadFile = File(...),
    document_type: str = Form(default="general"),
    project_id: int | None = Form(default=None),
    property_id: int | None = Form(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    membership = _require_member(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES | {"report_officer"}:
        raise HTTPException(status_code=403, detail="You do not have permission to upload documents")
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail="Only PDF and common image files are allowed")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Maximum upload size is 20 MB")
    if not _validate_file_signature(content, file.content_type):
        raise HTTPException(status_code=415, detail="File contents do not match the declared file type")

    if property_id is not None:
        property_record = db.query(Property).filter_by(id=property_id, organization_id=organization_id).first()
        if property_record is None:
            raise HTTPException(status_code=404, detail="Property not found in this organization")
        if project_id is not None and project_id != property_record.project_id:
            raise HTTPException(status_code=422, detail="Property does not belong to the selected project")
        project_id = property_record.project_id
    if project_id is not None and db.query(Project).filter_by(id=project_id, organization_id=organization_id).first() is None:
        raise HTTPException(status_code=404, detail="Project not found in this organization")

    original_name = Path(file.filename or "upload").name[:255]
    safe_name = "".join(character if character.isalnum() or character in ".- _" else "_" for character in original_name).strip() or "upload"
    storage_key = f"organizations/{organization_id}/documents/{uuid4().hex}_{safe_name}"
    checksum = hashlib.sha256(content).hexdigest()
    bucket = get_firebase_storage_bucket()
    blob = bucket.blob(storage_key)
    try:
        blob.upload_from_string(content, content_type=file.content_type)
        document = Document(
            organization_id=organization_id,
            project_id=project_id,
            property_id=property_id,
            document_type=document_type[:60],
            storage_key=storage_key,
            original_name=original_name,
            mime_type=file.content_type,
            size_bytes=len(content),
            checksum=checksum,
            uploaded_by=current_user.id,
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        return document
    except Exception:
        db.rollback()
        try:
            blob.delete()
        except Exception:
            pass
        raise HTTPException(status_code=502, detail="Document could not be stored")


@router.get("/organizations/{organization_id}/documents", response_model=list[DocumentResponse])
def list_documents(organization_id: int, project_id: int | None = None, property_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _require_member(db, organization_id, current_user.id)
    query = db.query(Document).filter(Document.organization_id == organization_id)
    if project_id is not None:
        query = query.filter(Document.project_id == project_id)
    if property_id is not None:
        query = query.filter(Document.property_id == property_id)
    return query.order_by(Document.created_at.desc()).all()


@router.get("/documents/{document_id}/download-url", response_model=DocumentDownloadResponse)
def create_document_download_url(document_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    document = db.query(Document).filter_by(id=document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    _require_member(db, document.organization_id, current_user.id)
    bucket = get_firebase_storage_bucket()
    blob = bucket.blob(document.storage_key)
    url = blob.generate_signed_url(version="v4", expiration=timedelta(minutes=5), method="GET")
    return DocumentDownloadResponse(download_url=url, expires_in_seconds=300)