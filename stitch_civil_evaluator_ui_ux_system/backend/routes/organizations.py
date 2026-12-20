from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import func

from database.database import get_db
from models.organization import Organization, OrganizationMember
from models.project import Project
from models.property import Property
from models.building import Building
from models.inspection import Inspection
from models.valuation import ValuationRecord
from models.report import Report
from models.user import User
from routes.auth import get_current_user
from schemas.organization import (
    OrganizationCreate,
    OrganizationMemberAdd,
    OrganizationMemberResponse,
    OrganizationMemberUpdate,
    OrganizationDashboardResponse,
    OrganizationResponse,
    OrganizationUpdate,
)

router = APIRouter()

ADMIN_ROLES = {"owner", "admin"}


def _require_org_admin(db: Session, organization_id: int, user: User) -> OrganizationMember:
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user.id, status="active"
    ).first()
    if membership is None or membership.role not in ADMIN_ROLES:
        raise HTTPException(status_code=403, detail="Organization owner or admin permission is required")
    return membership


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_organization(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    organization = Organization(**payload.model_dump())
    db.add(organization)
    db.flush()
    db.add(OrganizationMember(
        organization_id=organization.id,
        user_id=current_user.id,
        role="owner",
        status="active",
    ))
    db.commit()
    db.refresh(organization)
    return OrganizationResponse(
        id=organization.id,
        name=organization.name,
        legal_name=organization.legal_name,
        registration_number=organization.registration_number,
        email=organization.email,
        phone=organization.phone,
        address=organization.address,
        role="owner",
    )


@router.get("", response_model=list[OrganizationResponse])
def list_my_organizations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(Organization, OrganizationMember.role)
        .join(OrganizationMember, OrganizationMember.organization_id == Organization.id)
        .filter(OrganizationMember.user_id == current_user.id, OrganizationMember.status == "active")
        .all()
    )
    return [
        OrganizationResponse(
            id=org.id,
            name=org.name,
            legal_name=org.legal_name,
            registration_number=org.registration_number,
            email=org.email,
            phone=org.phone,
            address=org.address,
            role=role,
        )
        for org, role in rows
    ]


@router.patch("/{organization_id}", response_model=OrganizationResponse)
def update_organization(
    organization_id: int,
    payload: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    membership = _require_org_admin(db, organization_id, current_user)
    organization = db.query(Organization).filter_by(id=organization_id).first()
    if organization is None:
        raise HTTPException(status_code=404, detail="Organization not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(organization, field, str(value).lower() if field == "email" and value else value)
    db.commit()
    db.refresh(organization)
    return OrganizationResponse(
        id=organization.id, name=organization.name, legal_name=organization.legal_name,
        registration_number=organization.registration_number, email=organization.email,
        phone=organization.phone, address=organization.address, role=membership.role,
    )


@router.get("/{organization_id}/dashboard", response_model=OrganizationDashboardResponse)
def get_organization_dashboard(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=current_user.id, status="active"
    ).first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return OrganizationDashboardResponse(
        organization_id=organization_id,
        projects=db.query(func.count(Project.id)).filter(Project.organization_id == organization_id, Project.status != "archived").scalar() or 0,
        properties=db.query(func.count(Property.id)).filter(Property.organization_id == organization_id, Property.status == "active").scalar() or 0,
        buildings=db.query(func.count(Building.id)).filter(Building.organization_id == organization_id).scalar() or 0,
        inspections=db.query(func.count(Inspection.id)).filter(Inspection.organization_id == organization_id).scalar() or 0,
        valuations=db.query(func.count(ValuationRecord.id)).filter(ValuationRecord.organization_id == organization_id).scalar() or 0,
        reports=db.query(func.count(Report.id)).filter(Report.organization_id == organization_id).scalar() or 0,
    )


@router.get("/{organization_id}/members", response_model=list[OrganizationMemberResponse])
def list_organization_members(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_org_admin(db, organization_id, current_user)
    rows = (
        db.query(OrganizationMember, User)
        .join(User, User.id == OrganizationMember.user_id)
        .filter(OrganizationMember.organization_id == organization_id)
        .order_by(OrganizationMember.joined_at.asc())
        .all()
    )
    return [
        OrganizationMemberResponse(
            id=member.id,
            user_id=member.user_id,
            full_name=user.full_name,
            email=user.email,
            role=member.role,
            status=member.status,
            joined_at=member.joined_at,
        )
        for member, user in rows
    ]


@router.post("/{organization_id}/members", response_model=OrganizationMemberResponse, status_code=status.HTTP_201_CREATED)
def add_organization_member(
    organization_id: int,
    payload: OrganizationMemberAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    actor = _require_org_admin(db, organization_id, current_user)
    if payload.role == "admin" and actor.role != "owner":
        raise HTTPException(status_code=403, detail="Only the organization owner can assign the admin role")
    target_user = db.query(User).filter(User.email == str(payload.email).lower(), User.is_active.is_(True)).first()
    if target_user is None:
        raise HTTPException(status_code=404, detail="No active Civil Evaluator account exists for this email")
    existing = db.query(OrganizationMember).filter_by(organization_id=organization_id, user_id=target_user.id).first()
    if existing is not None:
        if existing.status == "active":
            raise HTTPException(status_code=409, detail="This user is already a member of the organization")
        existing.role = payload.role
        existing.status = "active"
        member = existing
    else:
        member = OrganizationMember(
            organization_id=organization_id,
            user_id=target_user.id,
            role=payload.role,
            status="active",
        )
        db.add(member)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This user is already a member of the organization")
    db.refresh(member)
    return OrganizationMemberResponse(
        id=member.id, user_id=target_user.id, full_name=target_user.full_name,
        email=target_user.email, role=member.role, status=member.status, joined_at=member.joined_at,
    )


@router.patch("/{organization_id}/members/{member_id}", response_model=OrganizationMemberResponse)
def update_organization_member(
    organization_id: int,
    member_id: int,
    payload: OrganizationMemberUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    actor = _require_org_admin(db, organization_id, current_user)
    if payload.role == "admin" and actor.role != "owner":
        raise HTTPException(status_code=403, detail="Only the organization owner can assign the admin role")
    member = db.query(OrganizationMember).filter_by(id=member_id, organization_id=organization_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="Organization member not found")
    if member.role == "owner":
        raise HTTPException(status_code=409, detail="The organization owner role cannot be changed here")
    if actor.role != "owner" and member.role == "admin":
        raise HTTPException(status_code=403, detail="Only the owner can change another admin's role")
    member.role = payload.role
    db.commit()
    db.refresh(member)
    target_user = db.query(User).filter_by(id=member.user_id).first()
    return OrganizationMemberResponse(
        id=member.id, user_id=member.user_id, full_name=target_user.full_name,
        email=target_user.email, role=member.role, status=member.status, joined_at=member.joined_at,
    )


@router.delete("/{organization_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_organization_member(
    organization_id: int,
    member_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    actor = _require_org_admin(db, organization_id, current_user)
    member = db.query(OrganizationMember).filter_by(id=member_id, organization_id=organization_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="Organization member not found")
    if member.role == "owner":
        raise HTTPException(status_code=409, detail="Transfer organization ownership before removing the owner")
    if actor.role != "owner" and member.role == "admin":
        raise HTTPException(status_code=403, detail="Only the owner can remove another admin")
    member.status = "removed"
    db.commit()