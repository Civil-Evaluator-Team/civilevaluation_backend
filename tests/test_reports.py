import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Organization, OrganizationMember, Project, Property, ReportTemplate, User
from routes.reports import create_report, generate_report, issue_report, list_reports, update_report
from schemas.report import ReportCreate, ReportUpdate
from services import local_storage


@pytest.fixture
def report_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    owner = User(firebase_uid="report-owner-uid", full_name="Report Owner", email="report-owner@example.com")
    outsider = User(firebase_uid="report-outsider-uid", full_name="Report Outsider", email="report-outsider@example.com")
    session.add_all([owner, outsider])
    session.flush()
    organization = Organization(name="Report Organization")
    session.add(organization)
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=owner.id, role="owner", status="active"))
    project = Project(organization_id=organization.id, name="Report Project", created_by=owner.id)
    session.add(project)
    session.flush()
    property_record = Property(
        organization_id=organization.id,
        project_id=project.id,
        name="Report Property",
        created_by=owner.id,
    )
    session.add(property_record)
    session.commit()
    try:
        yield session, owner, outsider, organization, property_record
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_owner_can_create_and_list_report(report_context):
    db, owner, _, organization, property_record = report_context

    report = create_report(
        organization.id,
        ReportCreate(property_id=property_record.id, report_number="CE-TEST-001"),
        db,
        owner,
    )
    rows = list_reports(organization.id, db, owner)

    assert report.report_number == "CE-TEST-001"
    assert report.status == "draft"
    assert len(rows) == 1
    assert rows[0].property_id == property_record.id


def test_non_member_cannot_list_reports(report_context):
    db, _, outsider, organization, _ = report_context

    with pytest.raises(HTTPException) as error:
        list_reports(organization.id, db, outsider)

    assert error.value.status_code == 403


def test_owner_can_edit_draft_report_number(report_context):
    db, owner, _, organization, property_record = report_context
    report = create_report(organization.id, ReportCreate(property_id=property_record.id), db, owner)

    updated = update_report(report.id, ReportUpdate(report_number="CE-REVISED-002"), db, owner)

    assert updated.report_number == "CE-REVISED-002"
    assert updated.version == 2
    assert updated.status == "draft"


def test_editing_generated_report_removes_superseded_pdf(report_context, tmp_path, monkeypatch):
    db, owner, _, organization, property_record = report_context
    monkeypatch.setattr(local_storage, "STORAGE_ROOT", tmp_path)
    report = create_report(organization.id, ReportCreate(property_id=property_record.id), db, owner)
    report.storage_key = f"organizations/{organization.id}/reports/old_v1.pdf"
    local_storage.save_file(report.storage_key, b"old report pdf")
    db.commit()

    updated = update_report(report.id, ReportUpdate(report_number="CE-REVISED-003"), db, owner)

    assert updated.storage_key is None
    assert not (tmp_path / f"organizations/{organization.id}/reports/old_v1.pdf").exists()


def test_failed_report_database_commit_removes_new_pdf(report_context, tmp_path, monkeypatch):
    db, owner, _, organization, property_record = report_context
    monkeypatch.setattr(local_storage, "STORAGE_ROOT", tmp_path)
    report = create_report(organization.id, ReportCreate(property_id=property_record.id), db, owner)

    def fail_commit():
        raise RuntimeError("simulated database failure")

    monkeypatch.setattr(db, "commit", fail_commit)
    with pytest.raises(HTTPException) as error:
        generate_report(report.id, db, owner)

    assert error.value.status_code == 500
    assert not list(tmp_path.rglob("*.pdf"))


def test_issued_report_cannot_be_issued_twice(report_context):
    db, owner, _, organization, property_record = report_context
    report = create_report(organization.id, ReportCreate(property_id=property_record.id), db, owner)
    report.storage_key = "organizations/1/reports/issued.pdf"
    report.status = "issued"
    db.commit()

    with pytest.raises(HTTPException) as error:
        issue_report(report.id, db, owner)

    assert error.value.status_code == 409


def test_issued_report_cannot_be_edited(report_context):
    db, owner, _, organization, property_record = report_context
    report = create_report(organization.id, ReportCreate(property_id=property_record.id), db, owner)
    report.status = "issued"
    db.commit()

    with pytest.raises(HTTPException) as error:
        update_report(report.id, ReportUpdate(report_number="CE-LOCKED"), db, owner)

    assert error.value.status_code == 409


def test_report_rejects_template_from_another_organization(report_context):
    db, owner, _, organization, property_record = report_context
    other_template = ReportTemplate(organization_id=9999, name="Private template", is_active=True, configuration={})
    db.add(other_template)
    db.commit()
    with pytest.raises(HTTPException) as error:
        create_report(
            organization.id, ReportCreate(property_id=property_record.id, template_id=other_template.id), db, owner
        )
    assert error.value.status_code == 404
