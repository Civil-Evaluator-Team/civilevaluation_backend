from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.database import get_db
from models.organization import OrganizationMember
from models.project import Project
from models.user import User
from routes.auth import get_current_user
from schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate

router = APIRouter()
MANAGER_ROLES = {"owner", "admin", "project_manager"}


def require_org_member(db: Session, organization_id: int, user: User) -> OrganizationMember:
    membership = db.query(OrganizationMember).filter(
        OrganizationMember.organization_id == organization_id,
        OrganizationMember.user_id == user.id,
        OrganizationMember.status == "active",
    ).first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return membership


def require_project_manager(membership: OrganizationMember):
    if membership.role not in MANAGER_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to manage projects")


@router.post("/organizations/{organization_id}/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    organization_id: int,
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    membership = require_org_member(db, organization_id, current_user)
    require_project_manager(membership)
    project = Project(organization_id=organization_id, created_by=current_user.id, **payload.model_dump())
    db.add(project)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Project code already exists in this organization")
    db.refresh(project)
    return project


@router.get("/organizations/{organization_id}/projects", response_model=list[ProjectResponse])
def list_projects(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    require_org_member(db, organization_id, current_user)
    return db.query(Project).filter(
        Project.organization_id == organization_id,
        Project.status != "archived",
    ).order_by(Project.created_at.desc()).all()


@router.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    require_org_member(db, project.organization_id, current_user)
    return project


@router.patch("/projects/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    membership = require_org_member(db, project.organization_id, current_user)
    require_project_manager(membership)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    if project.start_date and project.end_date and project.end_date < project.start_date:
        raise HTTPException(status_code=422, detail="end_date cannot be earlier than start_date")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Project code already exists in this organization")
    db.refresh(project)
    return project


@router.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def archive_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    membership = require_org_member(db, project.organization_id, current_user)
    require_project_manager(membership)
    project.status = "archived"
    db.commit()