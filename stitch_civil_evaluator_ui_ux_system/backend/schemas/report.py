from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReportCreate(BaseModel):
    property_id: int
    valuation_record_id: int | None = None
    report_number: str | None = Field(default=None, max_length=80)
    template_id: int | None = None


class ReportUpdate(BaseModel):
    report_number: str = Field(min_length=1, max_length=80)


class ReportResponse(BaseModel):
    id: int
    organization_id: int
    project_id: int | None
    property_id: int | None
    valuation_record_id: int | None
    report_number: str
    template_id: int | None
    status: str
    version: int
    generated_by: int
    issued_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class ReportDownloadResponse(BaseModel):
    download_url: str
    expires_in_seconds: int