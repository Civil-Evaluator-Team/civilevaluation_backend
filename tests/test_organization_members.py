import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import Organization, OrganizationMember, User
from routes.organizations import (
    add_organization_member,
    get_organization_dashboard,
    list_organization_members,
    update_organization_member,
)
from schemas.organization import OrganizationMemberAdd, OrganizationMemberUpdate


@pytest.fixture
def organization_context():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    owner = User(firebase_uid="org-owner-uid", full_name="Organization Owner", email="org-owner@example.com")
    admin = User(firebase_uid="org-admin-uid", full_name="Organization Admin", email="org-admin@example.com")
    engineer = User(firebase_uid="org-engineer-uid", full_name="Site Engineer", email="site-engineer@example.com")
    session.add_all([owner, admin, engineer])
    session.flush()
    organization = Organization(name="Organization Test")
    session.add(organization)
    session.flush()
    owner_membership = OrganizationMember(organization_id=organization.id, user_id=owner.id, role="owner", status="active")
    admin_membership = OrganizationMember(organization_id=organization.id, user_id=admin.id, role="admin", status="active")
    session.add_all([owner_membership, admin_membership])
    session.commit()
    try:
        yield session, owner, admin, engineer, organization, owner_membership
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_owner_can_add_existing_user_and_list_members(organization_context):
    db, owner, _, engineer, organization, _ = organization_context

    member = add_organization_member(
        organization.id,
        OrganizationMemberAdd(email=engineer.email, role="engineer"),
        db,
        owner,
    )
    rows = list_organization_members(organization.id, db, owner)

    assert member.email == engineer.email
    assert member.role == "engineer"
    assert len(rows) == 3


def test_admin_cannot_assign_admin_role(organization_context):
    db, _, admin, engineer, organization, _ = organization_context

    with pytest.raises(HTTPException) as error:
        add_organization_member(
            organization.id,
            OrganizationMemberAdd(email=engineer.email, role="admin"),
            db,
            admin,
        )

    assert error.value.status_code == 403


def test_organization_dashboard_returns_tenant_scoped_counts(organization_context):
    db, owner, _, _, organization, _ = organization_context

    stats = get_organization_dashboard(organization.id, db, owner)

    assert stats.organization_id == organization.id
    assert stats.projects == 0
    assert stats.properties == 0
    assert stats.reports == 0


def test_admin_cannot_promote_another_member_to_admin(organization_context):
    db, owner, admin, engineer, organization, _ = organization_context
    member = add_organization_member(
        organization.id,
        OrganizationMemberAdd(email=engineer.email, role="engineer"),
        db,
        owner,
    )

    with pytest.raises(HTTPException) as error:
        update_organization_member(
            organization.id,
            member.id,
            OrganizationMemberUpdate(role="admin"),
            db,
            admin,
        )

    assert error.value.status_code == 403
