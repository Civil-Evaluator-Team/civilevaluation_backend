import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Organization, OrganizationMember, User
from routes.projects import create_project, list_projects
from schemas.project import ProjectCreate


@pytest.fixture
def project_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="project-test-uid", full_name="Project Owner", email="owner@example.com")
    other_user = User(firebase_uid="other-test-uid", full_name="Other User", email="other@example.com")
    session.add_all([user, other_user])
    session.flush()
    organization = Organization(name="Project Test Organization")
    other_organization = Organization(name="Other Organization")
    session.add_all([organization, other_organization])
    session.flush()
    session.add(OrganizationMember(organization_id=organization.id, user_id=user.id, role="owner", status="active"))
    session.add(OrganizationMember(organization_id=other_organization.id, user_id=other_user.id, role="owner", status="active"))
    session.commit()
    try:
        yield session, user, other_user, organization, other_organization
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_owner_can_create_and_list_project(project_context):
    db, user, _, organization, _ = project_context
    payload = ProjectCreate(name="Residential Building Evaluation", project_code="CE-001")

    project = create_project(organization.id, payload, db, user)
    projects = list_projects(organization.id, db, user)

    assert project.name == "Residential Building Evaluation"
    assert project.created_by == user.id
    assert len(projects) == 1


def test_user_cannot_access_another_organization_projects(project_context):
    db, user, _, _, other_organization = project_context

    with pytest.raises(HTTPException) as error:
        list_projects(other_organization.id, db, user)

    assert error.value.status_code == 403


def test_non_manager_cannot_create_project(project_context):
    db, user, _, organization, _ = project_context
    membership = db.query(OrganizationMember).filter_by(organization_id=organization.id, user_id=user.id).first()
    membership.role = "engineer"
    db.commit()

    with pytest.raises(HTTPException) as error:
        create_project(organization.id, ProjectCreate(name="Not Allowed"), db, user)

    assert error.value.status_code == 403