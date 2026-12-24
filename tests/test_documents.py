import pytest
from io import BytesIO
from fastapi import HTTPException
from starlette.datastructures import UploadFile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Document, Organization, OrganizationMember, User
from routes.documents import list_documents, upload_document, _validate_file_signature


@pytest.fixture
def document_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="document-test-uid", full_name="Document User", email="documents@example.com")
    outsider = User(firebase_uid="document-outsider-uid", full_name="Outsider", email="outsider@example.com")
    viewer = User(firebase_uid="document-viewer-uid", full_name="Viewer", email="viewer@example.com")
    session.add_all([user, outsider, viewer])
    session.flush()
    organization = Organization(name="Document Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="owner", status="active"))
    session.add(OrganizationMember(organization_id=organization.id, user_id=viewer.id, role="viewer", status="active"))
    document = Document(
        organization_id=organization.id,
        document_type="plan",
        storage_key="organizations/1/documents/test.pdf",
        original_name="site-plan.pdf",
        mime_type="application/pdf",
        size_bytes=100,
        checksum="a" * 64,
        uploaded_by=user.id,
    )
    session.add(document)
    session.commit()
    try:
        yield session, user, outsider, organization, viewer
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_member_can_list_organization_documents(document_context):
    db, user, _, organization, _ = document_context
    rows = list_documents(organization.id, None, None, db, user)
    assert len(rows) == 1
    assert rows[0].original_name == "site-plan.pdf"


def test_non_member_cannot_list_organization_documents(document_context):
    db, _, outsider, organization, _ = document_context
    with pytest.raises(HTTPException) as error:
        list_documents(organization.id, None, None, db, outsider)
    assert error.value.status_code == 403


def test_viewer_cannot_upload_documents(document_context):
    db, _, _, organization, viewer = document_context
    upload = UploadFile(filename="site.pdf", file=BytesIO(b"%PDF-1.7 test"), headers={"content-type": "application/pdf"})
    with pytest.raises(HTTPException) as error:
        import asyncio
        asyncio.run(upload_document(organization.id, upload, "plan", None, None, db, viewer))
    assert error.value.status_code == 403


@pytest.mark.parametrize("mime_type,content", [
    ("application/pdf", b"%PDF-1.7"),
    ("image/jpeg", b"\xff\xd8\xff\xe0"),
    ("image/png", b"\x89PNG\r\n\x1a\n"),
    ("image/webp", b"RIFFxxxxWEBP"),
])
def test_document_signature_accepts_matching_content(mime_type, content):
    assert _validate_file_signature(content, mime_type)


def test_document_signature_rejects_mismatched_content():
    assert not _validate_file_signature(b"not a pdf", "application/pdf")