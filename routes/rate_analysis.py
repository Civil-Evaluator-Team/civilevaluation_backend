from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.database import get_db
from models.organization import OrganizationMember
from models.project import Project
from models.rate_analysis import RateAnalysis
from models.user import User
from routes.auth import get_current_user
from routes.properties import WRITE_ROLES
from schemas.rate_analysis import RateAnalysisCreate, RateAnalysisResponse
from services.rate_analysis_service import calculate_unit_rate

router = APIRouter()


def _membership(db: Session, organization_id: int, user_id: int):
    member = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user_id, status="active"
    ).first()
    if member is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return member


@router.post("/rate-analyses/preview")
def preview_rate_analysis(payload: RateAnalysisCreate, current_user: User = Depends(get_current_user)):
    try:
        return calculate_unit_rate(
            [item.model_dump(mode="json") for item in payload.resources],
            payload.overhead_percent, payload.profit_percent, payload.tax_percent,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@router.get("/organizations/{organization_id}/rate-analyses", response_model=list[RateAnalysisResponse])
def list_rate_analyses(organization_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _membership(db, organization_id, current_user.id)
    return (db.query(RateAnalysis)
            .filter_by(organization_id=organization_id, created_by=current_user.id)
            .order_by(RateAnalysis.created_at.desc(), RateAnalysis.id.desc()).all())


@router.post("/organizations/{organization_id}/rate-analyses", response_model=RateAnalysisResponse, status_code=status.HTTP_201_CREATED)
def create_rate_analysis(organization_id: int, payload: RateAnalysisCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _membership(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to save rate analyses")
    if payload.project_id is not None and db.query(Project).filter_by(
        id=payload.project_id, organization_id=organization_id
    ).first() is None:
        raise HTTPException(status_code=404, detail="Project not found in this organization")
    try:
        result = calculate_unit_rate(
            [item.model_dump(mode="json") for item in payload.resources],
            payload.overhead_percent, payload.profit_percent, payload.tax_percent,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    record = RateAnalysis(
        organization_id=organization_id, project_id=payload.project_id,
        title=payload.title.strip(), item_description=payload.item_description.strip(),
        unit=payload.unit, currency=payload.currency.upper(), resources=result["resources"],
        overhead_percent=result["overhead_percent"], overhead_amount=result["overhead_amount"],
        profit_percent=result["profit_percent"], profit_amount=result["profit_amount"],
        tax_percent=result["tax_percent"], tax_amount=result["tax_amount"],
        direct_cost=result["direct_cost"], total_rate=result["total_rate"],
        formula_version=result["formula_version"], notes=payload.notes, created_by=current_user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/organizations/{organization_id}/rate-analyses/{rate_analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rate_analysis(organization_id: int, rate_analysis_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _membership(db, organization_id, current_user.id)
    if membership.role not in WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to delete rate analyses")
    record = db.query(RateAnalysis).filter_by(
        id=rate_analysis_id, organization_id=organization_id, created_by=current_user.id
    ).first()
    if record is None:
        raise HTTPException(status_code=404, detail="Rate analysis not found")
    db.delete(record)
    db.commit()