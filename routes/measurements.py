from decimal import InvalidOperation

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.database import get_db
from models.building import Building
from models.measurement import Measurement
from models.organization import OrganizationMember
from models.project import Project
from models.property import Property
from models.user import User
from routes.auth import get_current_user
from routes.properties import WRITE_ROLES
from schemas.measurement import MeasurementCalculateRequest, MeasurementCalculationResponse, MeasurementCreate, MeasurementResponse
from services.measurement_service import FORMULA_VERSION, calculate_measurement

router = APIRouter()


def _get_membership(db: Session, organization_id: int, user_id: int):
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user_id, status="active"
    ).first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return membership


@router.post("/measurements/calculate", response_model=MeasurementCalculationResponse)
def calculate_measurement_preview(payload: MeasurementCalculateRequest, current_user: User = Depends(get_current_user)):
    try:
        result = calculate_measurement(payload.calculation_type, payload.dimensions)
    except (ValueError, InvalidOperation) as error:
        raise HTTPException(status_code=422, detail=str(error))
    return MeasurementCalculationResponse(
        calculation_type=payload.calculation_type,
        dimensions=payload.dimensions,
        result=result,
        formula_version=FORMULA_VERSION,
    )


@router.post("/organizations/{organization_id}/measurements", response_model=MeasurementResponse, status_code=status.HTTP_201_CREATED)
def create_measurement(organization_id: int, payload: MeasurementCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _get_membership(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to save measurements")
    project = db.query(Project).filter_by(id=payload.project_id, organization_id=organization_id).first()
    property_record = db.query(Property).filter_by(id=payload.property_id, organization_id=organization_id, project_id=payload.project_id).first()
    if project is None or property_record is None:
        raise HTTPException(status_code=404, detail="Project or property not found in this organization")
    if payload.building_id is not None:
        building = db.query(Building).filter_by(id=payload.building_id, property_id=property_record.id, organization_id=organization_id).first()
        if building is None:
            raise HTTPException(status_code=404, detail="Building not found under this property")
    try:
        result = calculate_measurement(payload.calculation_type, payload.dimensions)
    except (ValueError, InvalidOperation) as error:
        raise HTTPException(status_code=422, detail=str(error))
    record = Measurement(
        organization_id=organization_id,
        project_id=payload.project_id,
        property_id=payload.property_id,
        building_id=payload.building_id,
        title=payload.title,
        calculation_type=payload.calculation_type,
        dimensions={key: str(value) for key, value in payload.dimensions.items()},
        result=result,
        unit=payload.unit,
        formula_version=FORMULA_VERSION,
        notes=payload.notes,
        measured_by=current_user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/organizations/{organization_id}/measurements", response_model=list[MeasurementResponse])
def list_measurements(organization_id: int, property_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _get_membership(db, organization_id, current_user.id)
    query = db.query(Measurement).filter(Measurement.organization_id == organization_id)
    if property_id is not None:
        query = query.filter(Measurement.property_id == property_id)
    return query.order_by(Measurement.measured_at.desc()).all()