from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class InspectionCreate(BaseModel):
    property_id: int
    building_id: int | None = None
    inspection_date: date
    status: str = Field(default="draft", pattern="^(draft|in_progress|completed|reviewed)$")
    overall_condition: str | None = Field(default=None, pattern="^(excellent|good|fair|poor|critical)$")
    summary: str | None = None


class InspectionResponse(BaseModel):
    id: int
    organization_id: int
    property_id: int
    building_id: int | None
    inspector_id: int
    inspection_date: date
    status: str
    overall_condition: str | None
    summary: str | None

    model_config = ConfigDict(from_attributes=True)


class ObservationCreate(BaseModel):
    component: str = Field(min_length=2, max_length=100)
    defect_type: str = Field(min_length=2, max_length=100)
    severity: str = Field(default="moderate", pattern="^(low|moderate|high|critical)$")
    description: str = Field(min_length=3)
    recommendation: str | None = None
    location_reference: str | None = Field(default=None, max_length=180)


class ObservationResponse(BaseModel):
    id: int
    inspection_id: int
    component: str
    defect_type: str
    severity: str
    description: str
    recommendation: str | None
    location_reference: str | None

    model_config = ConfigDict(from_attributes=True)