from decimal import InvalidOperation

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.database import get_db
from models.calculation import Calculation
from models.organization import OrganizationMember
from models.project import Project
from models.property import Property
from models.user import User
from routes.auth import get_current_user
from routes.properties import WRITE_ROLES
from schemas.calculation import CalculationCreate, CalculationResponse
from services.measurement_service import FORMULA_VERSION, calculate_measurement, result_unit_for

router = APIRouter()


def _membership(db: Session, organization_id: int, user_id: int):
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user_id, status="active"
    ).first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return membership


@router.get("/organizations/{organization_id}/calculations", response_model=list[CalculationResponse])
def list_calculations(organization_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _membership(db, organization_id, current_user.id)
    return (db.query(Calculation)
            .filter(Calculation.organization_id == organization_id, Calculation.created_by == current_user.id)
            .order_by(Calculation.created_at.desc(), Calculation.id.desc()).all())


@router.post("/organizations/{organization_id}/calculations", response_model=CalculationResponse, status_code=status.HTTP_201_CREATED)
def save_calculation(organization_id: int, payload: CalculationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _membership(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to save calculations")
    project_id = payload.project_id
    if payload.project_id is not None:
        if db.query(Project).filter_by(id=payload.project_id, organization_id=organization_id).first() is None:
            raise HTTPException(status_code=404, detail="Project not found in this organization")
    if payload.property_id is not None:
        property_record = db.query(Property).filter_by(id=payload.property_id, organization_id=organization_id).first()
        if property_record is None:
            raise HTTPException(status_code=404, detail="Property not found in this organization or selected project")
        if project_id is not None and property_record.project_id != project_id:
            raise HTTPException(status_code=422, detail="Property does not belong to the selected project")
        project_id = property_record.project_id
    try:
        result = calculate_measurement(payload.calculation_type, payload.dimensions, payload.dimension_unit)
    except (ValueError, InvalidOperation) as error:
        raise HTTPException(status_code=422, detail=str(error))
    record = Calculation(
        organization_id=organization_id, project_id=project_id, property_id=payload.property_id,
        title=payload.title.strip(), category=payload.category, calculation_type=payload.calculation_type,
        dimensions={key: str(value) for key, value in payload.dimensions.items()},
        dimension_unit=payload.dimension_unit, result=result,
        result_unit=result_unit_for(payload.calculation_type, payload.dimension_unit),
        formula_version=FORMULA_VERSION, notes=payload.notes, created_by=current_user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/organizations/{organization_id}/calculations/{calculation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_calculation(organization_id: int, calculation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Return 404 for both missing records and non-members to avoid leaking record existence.
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=current_user.id, status="active"
    ).first()
    if membership is None:
        raise HTTPException(status_code=404, detail="Calculation not found")
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to delete calculations")
    record = db.query(Calculation).filter_by(
        id=calculation_id, organization_id=organization_id, created_by=current_user.id
    ).first()
    if record is None:
        raise HTTPException(status_code=404, detail="Calculation not found")
    db.delete(record)
    db.commit()