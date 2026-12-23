from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class RateResourceInput(BaseModel):
    resource_type: str = Field(pattern="^(material|labour|equipment|transport|other)$")
    description: str = Field(min_length=1, max_length=180)
    unit: str = Field(min_length=1, max_length=30)
    consumption: Decimal = Field(gt=0)
    rate: Decimal = Field(ge=0)
    wastage_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100)


class RateAnalysisCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    item_description: str = Field(min_length=2, max_length=2000)
    unit: str = Field(min_length=1, max_length=30)
    currency: str = Field(default="NPR", min_length=3, max_length=8)
    resources: list[RateResourceInput] = Field(min_length=1, max_length=100)
    overhead_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100)
    profit_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100)
    tax_percent: Decimal = Field(default=Decimal("0"), ge=0, le=100)
    project_id: int | None = None
    notes: str | None = None


class RateAnalysisResponse(BaseModel):
    id: int
    organization_id: int
    project_id: int | None
    title: str
    item_description: str
    unit: str
    currency: str
    resources: list[dict]
    overhead_percent: Decimal
    overhead_amount: Decimal
    profit_percent: Decimal
    profit_amount: Decimal
    tax_percent: Decimal
    tax_amount: Decimal
    direct_cost: Decimal
    total_rate: Decimal
    formula_version: str
    notes: str | None
    created_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)