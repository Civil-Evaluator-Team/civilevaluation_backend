from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class MeasurementCalculateRequest(BaseModel):
    calculation_type: str = Field(pattern="^(length|rectangle_area|triangle_area|circle_area|trapezoid_area|rectangular_volume|rectangle_perimeter|circle_circumference)$")
    dimensions: dict[str, Decimal]


class MeasurementCalculationResponse(BaseModel):
    calculation_type: str
    dimensions: dict[str, Decimal]
    result: Decimal
    formula_version: str = "1.0"


class MeasurementCreate(BaseModel):
    project_id: int
    property_id: int
    building_id: int | None = None
    title: str = Field(min_length=2, max_length=180)
    calculation_type: str = Field(pattern="^(length|rectangle_area|triangle_area|circle_area|trapezoid_area|rectangular_volume|rectangle_perimeter|circle_circumference)$")
    dimensions: dict[str, Decimal]
    unit: str = Field(min_length=1, max_length=30)
    notes: str | None = None


class MeasurementResponse(BaseModel):
    id: int
    organization_id: int
    project_id: int
    property_id: int
    building_id: int | None
    title: str
    calculation_type: str
    dimensions: dict
    result: Decimal
    unit: str
    formula_version: str
    notes: str | None

    model_config = ConfigDict(from_attributes=True)