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
from schemas.measurement import (MeasurementCalculateRequest, MeasurementCalculationResponse,
    MeasurementConvertRequest, MeasurementConvertResponse, MeasurementCreate, MeasurementResponse)
from services.measurement_service import (FORMULA_VERSION, UNIT_FACTORS, calculate_measurement,
    calculation_assumptions, convert_unit, formula_description, infer_dimension_unit,
    normalize_unit, result_unit_for)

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
    dimension_unit = payload.dimension_unit or "m"
    try:
        result = calculate_measurement(payload.calculation_type, payload.dimensions, dimension_unit)
    except (ValueError, InvalidOperation) as error:
        raise HTTPException(status_code=422, detail=str(error))
    return MeasurementCalculationResponse(
        calculation_type=payload.calculation_type,
        dimensions=payload.dimensions,
        dimension_unit=dimension_unit,
        result=result,
        result_unit=result_unit_for(payload.calculation_type, dimension_unit),
        formula=formula_description(payload.calculation_type),
        assumptions=calculation_assumptions(payload.calculation_type),
        formula_version=FORMULA_VERSION,
    )


@router.post("/measurements/convert", response_model=MeasurementConvertResponse)
def convert_measurement_unit(payload: MeasurementConvertRequest, current_user: User = Depends(get_current_user)):
    try:
        result = convert_unit(payload.value, payload.from_unit, payload.to_unit, payload.dimension)
    except (ValueError, InvalidOperation) as error:
        raise HTTPException(status_code=422, detail=str(error))
    return MeasurementConvertResponse(
        value=payload.value, from_unit=payload.from_unit, to_unit=payload.to_unit,
        dimension=payload.dimension, result=result,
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
    dimension_unit = payload.dimension_unit or infer_dimension_unit(payload.unit, payload.calculation_type)
    try:
        result = calculate_measurement(payload.calculation_type, payload.dimensions, dimension_unit)
    except (ValueError, InvalidOperation) as error:
        raise HTTPException(status_code=422, detail=str(error))
    result_unit = result_unit_for(payload.calculation_type, dimension_unit)
    requested_unit = normalize_unit(payload.unit)
    fixed_result_units = {
        "beam_udl_moment": "kN·m",
        "column_axial_stress": "MPa",
        "beam_udl_shear": "kN",
        "column_reinforcement_ratio": "%",
    }
    if payload.calculation_type in fixed_result_units:
        if payload.unit != fixed_result_units[payload.calculation_type]:
            raise HTTPException(status_code=422, detail=f"{payload.calculation_type} result unit must be {fixed_result_units[payload.calculation_type]}")
    elif payload.calculation_type == "brick_count":
        if requested_unit not in {"pcs", "piece", "pieces", "no", "nos"}:
            raise HTTPException(status_code=422, detail="Brick count must use pcs as its result unit")
    elif payload.calculation_type == "paint_litres":
        if requested_unit not in {"l", "litre", "liter"}:
            raise HTTPException(status_code=422, detail="Paint quantity must use litres as its result unit")
    else:
        result_dimension = (
            "mass" if payload.calculation_type == "steel_bar_weight" else
            "length" if payload.calculation_type in {"length", "rectangle_perimeter", "circle_circumference"} else
            "area" if payload.calculation_type in {"rectangle_area", "triangle_area", "heron_triangle_area", "circle_area", "trapezoid_area", "wall_area", "plaster_area"} else
            "volume"
        )
        if requested_unit not in UNIT_FACTORS[result_dimension]:
            raise HTTPException(status_code=422, detail=f"Result unit must be a valid {result_dimension} unit")
        try:
            result = convert_unit(result, result_unit, payload.unit, result_dimension)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error))
    record = Measurement(
        organization_id=organization_id,
        project_id=payload.project_id,
        property_id=payload.property_id,
        building_id=payload.building_id,
        title=payload.title,
        calculation_type=payload.calculation_type,
        dimensions={key: str(value) for key, value in payload.dimensions.items()},
        dimension_unit=dimension_unit,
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