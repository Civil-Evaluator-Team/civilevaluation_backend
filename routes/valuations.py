from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.database import get_db
from models.building import Building, BuildingFloor
from models.organization import OrganizationMember
from models.project import Project
from models.property import Property
from models.valuation import CostRecord, Sale, ValuationItem, ValuationRecord
from models.user import User
from routes.auth import get_current_user
from routes.properties import WRITE_ROLES
from schemas.valuation import CostCreate, CostResponse, SaleCreate, SaleResponse, ValuationCreate, ValuationResponse

router = APIRouter()


def _member(db: Session, organization_id: int, user_id: int):
    membership = db.query(OrganizationMember).filter_by(organization_id=organization_id, user_id=user_id, status="active").first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return membership


@router.post("/organizations/{organization_id}/properties/{property_id}/valuations", response_model=ValuationResponse, status_code=status.HTTP_201_CREATED)
def create_valuation(organization_id: int, property_id: int, payload: ValuationCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _member(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to prepare valuations")
    property_record = db.query(Property).filter_by(id=property_id, organization_id=organization_id).first()
    if property_record is None:
        raise HTTPException(status_code=404, detail="Property not found")
    if property_record.area is None or property_record.area <= 0 or not property_record.area_unit:
        raise HTTPException(status_code=422, detail="Enter the property area and area unit before valuation")
    if property_record.area_unit != payload.land_rate_unit:
        raise HTTPException(status_code=422, detail="Land rate unit must match the property's area unit")

    land_value = (Decimal(property_record.area) * payload.land_rate).quantize(Decimal("0.01"))
    building_value = Decimal("0.00")
    item_values = [{
        "component": "land", "description": "Land area multiplied by user-provided land rate",
        "quantity": Decimal(property_record.area), "unit": property_record.area_unit,
        "rate": payload.land_rate, "gross_value": land_value,
        "depreciation_percent": Decimal("0"), "net_value": land_value,
    }]

    buildings = db.query(Building).filter_by(property_id=property_id, organization_id=organization_id).all()
    valuation_year = payload.valuation_date.year
    for building in buildings:
        floors = db.query(BuildingFloor).filter_by(building_id=building.id).all()
        if not floors:
            continue
        area_total = Decimal("0")
        for floor in floors:
            if floor.floor_area is None:
                continue
            if floor.area_unit != payload.building_rate_unit:
                raise HTTPException(status_code=422, detail=f"All floor areas for {building.name} must use {payload.building_rate_unit}")
            area_total += Decimal(floor.floor_area)
        if area_total <= 0:
            continue
        gross = (area_total * payload.building_rate).quantize(Decimal("0.01"))
        age = max(0, valuation_year - (building.construction_year or valuation_year))
        depreciation = min(payload.annual_depreciation_percent * age, payload.max_depreciation_percent)
        net = (gross * (Decimal("1") - depreciation / Decimal("100"))).quantize(Decimal("0.01"))
        building_value += net
        item_values.append({
            "component": "building", "description": f"{building.name}; age {age} years; replacement cost less configured depreciation",
            "quantity": area_total, "unit": payload.building_rate_unit, "rate": payload.building_rate,
            "gross_value": gross, "depreciation_percent": depreciation, "net_value": net,
        })

    building_value = building_value.quantize(Decimal("0.01"))
    record = ValuationRecord(
        organization_id=organization_id, property_id=property_id, valuation_date=payload.valuation_date,
        method=payload.method, status="draft", land_value=land_value, building_value=building_value,
        total_value=(land_value + building_value).quantize(Decimal("0.01")), currency=payload.currency.upper(),
        annual_depreciation_percent=payload.annual_depreciation_percent,
        max_depreciation_percent=payload.max_depreciation_percent, prepared_by=current_user.id,
    )
    db.add(record)
    db.flush()
    for item in item_values:
        db.add(ValuationItem(valuation_record_id=record.id, **item))
    db.commit()
    db.refresh(record)
    return record


@router.get("/organizations/{organization_id}/valuations", response_model=list[ValuationResponse])
def list_valuations(organization_id: int, property_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _member(db, organization_id, current_user.id)
    query = db.query(ValuationRecord).filter(ValuationRecord.organization_id == organization_id)
    if property_id is not None:
        query = query.filter(ValuationRecord.property_id == property_id)
    return query.order_by(ValuationRecord.valuation_date.desc()).all()


@router.post("/organizations/{organization_id}/costs", response_model=CostResponse, status_code=status.HTTP_201_CREATED)
def create_cost(organization_id: int, payload: CostCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _member(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to record costs")
    property_record = None
    if payload.property_id is not None:
        property_record = db.query(Property).filter_by(id=payload.property_id, organization_id=organization_id).first()
        if property_record is None:
            raise HTTPException(status_code=404, detail="Property not found")
    if payload.project_id is not None and db.query(Project).filter_by(id=payload.project_id, organization_id=organization_id).first() is None:
        raise HTTPException(status_code=404, detail="Project not found")
    project_id = payload.project_id
    if property_record is not None:
        if project_id is not None and property_record.project_id != project_id:
            raise HTTPException(status_code=422, detail="Property does not belong to the selected project")
        project_id = property_record.project_id
    cost_data = payload.model_dump(exclude={"project_id"})
    cost = CostRecord(organization_id=organization_id, project_id=project_id, recorded_by=current_user.id, **cost_data)
    db.add(cost)
    db.commit()
    db.refresh(cost)
    return cost


@router.get("/organizations/{organization_id}/costs", response_model=list[CostResponse])
def list_costs(organization_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _member(db, organization_id, current_user.id)
    return db.query(CostRecord).filter_by(organization_id=organization_id).order_by(CostRecord.cost_date.desc()).all()


@router.post("/organizations/{organization_id}/sales", response_model=SaleResponse, status_code=status.HTTP_201_CREATED)
def create_sale(organization_id: int, payload: SaleCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _member(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to record sales")
    if db.query(Property).filter_by(id=payload.property_id, organization_id=organization_id).first() is None:
        raise HTTPException(status_code=404, detail="Property not found")
    sale = Sale(organization_id=organization_id, recorded_by=current_user.id, **payload.model_dump())
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale


@router.get("/organizations/{organization_id}/sales", response_model=list[SaleResponse])
def list_sales(organization_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _member(db, organization_id, current_user.id)
    return db.query(Sale).filter_by(organization_id=organization_id).order_by(Sale.sale_date.desc()).all()