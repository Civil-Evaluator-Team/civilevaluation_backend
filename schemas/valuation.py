from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ValuationCreate(BaseModel):
    valuation_date: date
    method: str = Field(min_length=3, max_length=100)
    land_rate: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    land_rate_unit: str = Field(min_length=1, max_length=30)
    building_rate: Decimal = Field(ge=0, max_digits=18, decimal_places=4)
    building_rate_unit: str = Field(min_length=1, max_length=30)
    annual_depreciation_percent: Decimal = Field(ge=0, le=100, max_digits=7, decimal_places=3)
    max_depreciation_percent: Decimal = Field(ge=0, le=100, max_digits=7, decimal_places=3)
    currency: str = Field(default="NPR", min_length=3, max_length=8)


class ValuationResponse(BaseModel):
    id: int
    organization_id: int
    property_id: int
    valuation_date: date
    method: str
    status: str
    land_value: Decimal
    building_value: Decimal
    total_value: Decimal
    currency: str
    annual_depreciation_percent: Decimal
    max_depreciation_percent: Decimal
    prepared_by: int

    model_config = ConfigDict(from_attributes=True)


class CostCreate(BaseModel):
    project_id: int | None = None
    property_id: int | None = None
    category: str = Field(min_length=2, max_length=80)
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    currency: str = Field(default="NPR", min_length=3, max_length=8)
    cost_date: date
    description: str | None = None


class CostResponse(BaseModel):
    id: int
    organization_id: int
    project_id: int | None
    property_id: int | None
    category: str
    amount: Decimal
    currency: str
    cost_date: date
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class SaleCreate(BaseModel):
    property_id: int
    sale_date: date
    asking_price: Decimal | None = Field(default=None, ge=0, max_digits=18, decimal_places=2)
    sale_price: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    acquisition_cost: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    transaction_cost: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    currency: str = Field(default="NPR", min_length=3, max_length=8)
    status: str = Field(default="completed", pattern="^(draft|under_offer|completed|cancelled)$")
    notes: str | None = None


class SaleResponse(BaseModel):
    id: int
    organization_id: int
    property_id: int
    sale_date: date
    asking_price: Decimal | None
    sale_price: Decimal
    acquisition_cost: Decimal
    transaction_cost: Decimal
    currency: str
    status: str
    notes: str | None
    profit_loss: Decimal

    model_config = ConfigDict(from_attributes=True)