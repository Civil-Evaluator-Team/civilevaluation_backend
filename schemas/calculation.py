from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CalculationCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    category: str = Field(default="quantity", pattern="^(quantity|geometry|material|earthwork|design)$")
    calculation_type: str = Field(min_length=2, max_length=60)
    dimensions: dict[str, Decimal] = Field(min_length=1)
    dimension_unit: str = Field(default="m", min_length=1, max_length=12)
    notes: str | None = None
    project_id: int | None = None
    property_id: int | None = None


class CalculationResponse(BaseModel):
    id: int
    organization_id: int
    project_id: int | None
    property_id: int | None
    title: str
    category: str
    calculation_type: str
    dimensions: dict
    dimension_unit: str
    result: Decimal
    result_unit: str
    formula_version: str
    notes: str | None
    created_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)