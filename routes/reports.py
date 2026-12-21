from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database.database import get_db
from models.building import Building
from models.inspection import Inspection
from models.measurement import Measurement
from models.organization import Organization, OrganizationMember
from models.project import Project
from models.property import Property
from models.report import Report, ReportTemplate
from models.valuation import ValuationRecord
from models.user import User
from routes.auth import get_current_user
from routes.properties import WRITE_ROLES
from schemas.report import ReportCreate, ReportResponse, ReportUpdate
from services.local_storage import save_file, read_file, delete_file
from services.report_service import build_property_report

router = APIRouter()
REPORT_WRITE_ROLES = WRITE_ROLES | {"report_officer"}


def _member(db: Session, organization_id: int, user_id: int):
    membership = db.query(OrganizationMember).filter_by(organization_id=organization_id, user_id=user_id, status="active").first()
    if membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return membership


@router.post("/organizations/{organization_id}/reports", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(organization_id: int, payload: ReportCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    membership = _member(db, organization_id, current_user.id)
    if membership.role not in REPORT_WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to create reports")
    property_record = db.query(Property).filter_by(id=payload.property_id, organization_id=organization_id).first()
    if property_record is None:
        raise HTTPException(status_code=404, detail="Property not found")
    valuation = None
    if payload.valuation_record_id is not None:
        valuation = db.query(ValuationRecord).filter_by(id=payload.valuation_record_id, organization_id=organization_id, property_id=property_record.id).first()
        if valuation is None:
            raise HTTPException(status_code=404, detail="Valuation not found for this property")
    if payload.template_id is not None:
        template = db.query(ReportTemplate).filter(
            ReportTemplate.id == payload.template_id,
            ReportTemplate.is_active.is_(True),
            (ReportTemplate.organization_id.is_(None) | (ReportTemplate.organization_id == organization_id)),
        ).first()
        if template is None:
            raise HTTPException(status_code=404, detail="Active report template not found in this organization")
    report = Report(
        organization_id=organization_id,
        project_id=property_record.project_id,
        property_id=property_record.id,
        valuation_record_id=payload.valuation_record_id,
        report_number=payload.report_number or f"CE-{organization_id}-{datetime.now(timezone.utc).year}-{uuid4().hex[:6].upper()}",
        template_id=payload.template_id,
        status="draft",
        generated_by=current_user.id,
    )
    db.add(report)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Report number already exists or report could not be created")
    db.refresh(report)
    return report


@router.get("/organizations/{organization_id}/reports", response_model=list[ReportResponse])
def list_reports(organization_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _member(db, organization_id, current_user.id)
    return db.query(Report).filter_by(organization_id=organization_id).order_by(Report.created_at.desc()).all()


@router.patch("/reports/{report_id}", response_model=ReportResponse)
def update_report(
    report_id: int,
    payload: ReportUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter_by(id=report_id).first()
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    membership = _member(db, report.organization_id, current_user.id)
    if membership.role not in REPORT_WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to edit reports")
    if report.status == "issued":
        raise HTTPException(status_code=409, detail="Issued reports are immutable; create a new report revision")
    previous_storage_key = report.storage_key
    report.report_number = payload.report_number.strip()
    report.storage_key = None
    report.status = "draft"
    report.version += 1
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A report with this number already exists in the organization")
    if previous_storage_key:
        try:
            delete_file(previous_storage_key)
        except (OSError, ValueError):
            # The database no longer references this file. A cleanup failure
            # must not turn a successful report revision into a failed request.
            pass
    db.refresh(report)
    return report


@router.post("/reports/{report_id}/generate", response_model=ReportResponse)
def generate_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(Report).filter_by(id=report_id).first()
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    membership = _member(db, report.organization_id, current_user.id)
    if membership.role not in REPORT_WRITE_ROLES:
        raise HTTPException(status_code=403, detail="You do not have permission to generate reports")
    property_record = db.query(Property).filter_by(id=report.property_id, organization_id=report.organization_id).first()
    organization = db.query(Organization).filter_by(id=report.organization_id).first()
    if property_record is None or organization is None:
        raise HTTPException(status_code=404, detail="Report source records were not found")
    project = db.query(Project).filter_by(id=report.project_id, organization_id=report.organization_id).first() if report.project_id else None
    buildings = db.query(Building).filter_by(property_id=property_record.id, organization_id=report.organization_id).all()
    inspections = db.query(Inspection).filter_by(property_id=property_record.id, organization_id=report.organization_id).all()
    measurements = db.query(Measurement).filter_by(property_id=property_record.id, organization_id=report.organization_id).all()
    valuation = db.query(ValuationRecord).filter_by(
        id=report.valuation_record_id, organization_id=report.organization_id, property_id=property_record.id
    ).first() if report.valuation_record_id else None
    pdf_bytes = build_property_report(
        report_number=report.report_number,
        organization=organization,
        project=project,
        property_record=property_record,
        buildings=buildings,
        inspections=inspections,
        measurements=measurements,
        valuation=valuation,
    )
    storage_key = f"organizations/{report.organization_id}/reports/{report.report_number}_v{report.version}.pdf"
    try:
        save_file(storage_key, pdf_bytes)
    except Exception:
        raise HTTPException(status_code=500, detail="Generated PDF could not be stored locally")
    report.storage_key = storage_key
    report.status = "generated"
    try:
        db.commit()
    except Exception:
        db.rollback()
        try:
            delete_file(storage_key)
        except (OSError, ValueError):
            pass
        raise HTTPException(status_code=500, detail="Generated report could not be saved to the database")
    db.refresh(report)
    return report


@router.get("/reports/{report_id}/download-url")
def get_report_download_url(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(Report).filter_by(id=report_id).first()
    if report is None or not report.storage_key:
        raise HTTPException(status_code=404, detail="Generated report not found")
    _member(db, report.organization_id, current_user.id)
    try:
        path = read_file(report.storage_key)
    except (FileNotFoundError, ValueError):
        raise HTTPException(status_code=404, detail="Local report file not found")
    return FileResponse(path, media_type="application/pdf", filename=f"{report.report_number}.pdf")


@router.post("/reports/{report_id}/issue", response_model=ReportResponse)
def issue_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(Report).filter_by(id=report_id).first()
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    membership = _member(db, report.organization_id, current_user.id)
    if membership.role not in {"owner", "admin", "project_manager", "report_officer"}:
        raise HTTPException(status_code=403, detail="You do not have permission to issue reports")
    if report.status == "issued":
        raise HTTPException(status_code=409, detail="This report has already been issued")
    if not report.storage_key:
        raise HTTPException(status_code=409, detail="Generate the PDF before issuing this report")
    report.status = "issued"
    report.issued_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(report)
    return report