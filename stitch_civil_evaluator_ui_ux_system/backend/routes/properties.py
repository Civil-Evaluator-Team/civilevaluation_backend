from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.database import get_db
from models.building import Building, BuildingFloor
from models.organization import OrganizationMember
from models.project import Project
from models.property import Property, PropertyLocation
from models.user import User
from routes.auth import get_current_user
from schemas.building import BuildingCreate, BuildingFloorCreate, BuildingFloorResponse, BuildingResponse
from schemas.property import PropertyCreate, PropertyResponse

router = APIRouter()
WRITE_ROLES = {"owner", "admin", "project_manager", "engineer", "evaluator"}


def _membership(db: Session, organization_id: int, user: User):
    member = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user.id, status="active"
    ).first()
    if member is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return member


def _require_writer(member: OrganizationMember):
    if member.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to edit engineering records")


@router.post("/organizations/{organization_id}/properties", response_model=PropertyResponse, status_code=status.HTTP_201_CREATED)
def create_property(organization_id: int, payload: PropertyCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    member = _membership(db, organization_id, current_user)
    _require_writer(member)
    project = db.query(Project).filter_by(id=payload.project_id, organization_id=organization_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found in this organization")
    values = payload.model_dump(exclude={"location"})
    property_record = Property(organization_id=organization_id, created_by=current_user.id, **values)
    if payload.location:
        property_record.location = PropertyLocation(**payload.location.model_dump())
    db.add(property_record)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Property code already exists in this organization")
    db.refresh(property_record)
    return property_record


@router.get("/organizations/{organization_id}/properties", response_model=list[PropertyResponse])
def list_properties(organization_id: int, project_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _membership(db, organization_id, current_user)
    query = db.query(Property).filter(Property.organization_id == organization_id, Property.status == "active")
    if project_id is not None:
        query = query.filter(Property.project_id == project_id)
    return query.order_by(Property.created_at.desc()).all()


@router.get("/properties/{property_id}/buildings", response_model=list[BuildingResponse])
def list_buildings(property_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    property_record = db.query(Property).filter_by(id=property_id).first()
    if property_record is None:
        raise HTTPException(status_code=404, detail="Property not found")
    _membership(db, property_record.organization_id, current_user)
    return db.query(Building).filter_by(property_id=property_id).order_by(Building.id.desc()).all()


@router.post("/properties/{property_id}/buildings", response_model=BuildingResponse, status_code=status.HTTP_201_CREATED)
def create_building(property_id: int, payload: BuildingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    property_record = db.query(Property).filter_by(id=property_id).first()
    if property_record is None:
        raise HTTPException(status_code=404, detail="Property not found")
    member = _membership(db, property_record.organization_id, current_user)
    _require_writer(member)
    building = Building(property_id=property_id, organization_id=property_record.organization_id, **payload.model_dump())
    db.add(building)
    db.commit()
    db.refresh(building)
    return building


@router.get("/buildings/{building_id}/floors", response_model=list[BuildingFloorResponse])
def list_building_floors(building_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    building = db.query(Building).filter_by(id=building_id).first()
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found")
    _membership(db, building.organization_id, current_user)
    return db.query(BuildingFloor).filter_by(building_id=building_id).order_by(BuildingFloor.floor_number).all()


@router.post("/buildings/{building_id}/floors", response_model=BuildingFloorResponse, status_code=status.HTTP_201_CREATED)
def create_building_floor(building_id: int, payload: BuildingFloorCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    building = db.query(Building).filter_by(id=building_id).first()
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found")
    member = _membership(db, building.organization_id, current_user)
    _require_writer(member)
    floor = BuildingFloor(building_id=building_id, **payload.model_dump())
    db.add(floor)
    db.commit()
    db.refresh(floor)
    return floor