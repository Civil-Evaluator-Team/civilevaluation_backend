from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.database import get_db
from models.building import Building
from models.inspection import Inspection, Observation
from models.organization import OrganizationMember
from models.property import Property
from models.user import User
from routes.auth import get_current_user
from routes.properties import WRITE_ROLES
from schemas.inspection import InspectionCreate, InspectionResponse, ObservationCreate, ObservationResponse

router = APIRouter()


def _member(db: Session, organization_id: int, user_id: int):
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user_id, status="active"
    ).first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return membership


@router.post("/organizations/{organization_id}/inspections", response_model=InspectionResponse, status_code=status.HTTP_201_CREATED)
def create_inspection(organization_id: int, payload: InspectionCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _member(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to create inspections")
    property_record = db.query(Property).filter_by(id=payload.property_id, organization_id=organization_id).first()
    if property_record is None:
        raise HTTPException(status_code=404, detail="Property not found in this organization")
    if payload.building_id is not None:
        building = db.query(Building).filter_by(id=payload.building_id, property_id=property_record.id, organization_id=organization_id).first()
        if building is None:
            raise HTTPException(status_code=404, detail="Building not found under this property")
    inspection = Inspection(organization_id=organization_id, inspector_id=current_user.id, **payload.model_dump())
    db.add(inspection)
    db.commit()
    db.refresh(inspection)
    return inspection


@router.get("/organizations/{organization_id}/inspections", response_model=list[InspectionResponse])
def list_inspections(organization_id: int, property_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _member(db, organization_id, current_user.id)
    query = db.query(Inspection).filter(Inspection.organization_id == organization_id)
    if property_id is not None:
        query = query.filter(Inspection.property_id == property_id)
    return query.order_by(Inspection.inspection_date.desc()).all()


@router.post("/inspections/{inspection_id}/observations", response_model=ObservationResponse, status_code=status.HTTP_201_CREATED)
def create_observation(inspection_id: int, payload: ObservationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    inspection = db.query(Inspection).filter_by(id=inspection_id).first()
    if inspection is None:
        raise HTTPException(status_code=404, detail="Inspection not found")
    membership = _member(db, inspection.organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to add inspection observations")
    observation = Observation(inspection_id=inspection_id, **payload.model_dump())
    db.add(observation)
    db.commit()
    db.refresh(observation)
    return observation


@router.get("/inspections/{inspection_id}/observations", response_model=list[ObservationResponse])
def list_observations(inspection_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    inspection = db.query(Inspection).filter_by(id=inspection_id).first()
    if inspection is None:
        raise HTTPException(status_code=404, detail="Inspection not found")
    _member(db, inspection.organization_id, current_user.id)
    return db.query(Observation).filter_by(inspection_id=inspection_id).order_by(Observation.created_at.desc()).all()