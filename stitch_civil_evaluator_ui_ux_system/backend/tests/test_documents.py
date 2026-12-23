import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Document, Organization, OrganizationMember, User
from routes.documents import list_documents


@pytest.fixture
def document_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="document-test-uid", full_name="Document User", email="documents@example.com")
    outsider = User(firebase_uid="document-outsider-uid", full_name="Outsider", email="outsider@example.com")
    session.add_all([user, outsider])
    session.flush()
    organization = Organization(name="Document Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="owner", status="active"))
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
        yield session, user, outsider, organization
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_member_can_list_organization_documents(document_context):
    db, user, _, organization = document_context
    rows = list_documents(organization.id, None, None, db, user)
    assert len(rows) == 1
    assert rows[0].original_name == "site-plan.pdf"


def test_non_member_cannot_list_organization_documents(document_context):
    db, _, outsider, organization = document_context
    with pytest.raises(HTTPException) as error:
        list_documents(organization.id, None, None, db, outsider)
    assert error.value.status_code == 403