from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


CALCULATION_TYPES = (
    "length|rectangle_area|triangle_area|heron_triangle_area|circle_area|trapezoid_area|"
    "rectangular_volume|excavation_volume|concrete_volume|average_end_area_volume|prismoidal_volume|"
    "rectangle_perimeter|circle_circumference|"
    "wall_area|plaster_area|brickwork_volume|brick_count|steel_bar_weight|paint_litres|"
    "beam_udl_moment|column_axial_stress|beam_udl_shear|column_reinforcement_ratio"
)


class MeasurementCalculateRequest(BaseModel):
    calculation_type: str = Field(pattern=f"^({CALCULATION_TYPES})$")
    dimensions: dict[str, Decimal] = Field(min_length=1)
    dimension_unit: str | None = Field(default=None, min_length=1, max_length=12)


class MeasurementCalculationResponse(BaseModel):
    calculation_type: str
    dimensions: dict[str, Decimal]
    dimension_unit: str = "m"
    result: Decimal
    result_unit: str
    formula: str
    assumptions: list[str]
    formula_version: str = "2.2"


class MeasurementConvertRequest(BaseModel):
    value: Decimal
    from_unit: str = Field(min_length=1, max_length=30)
    to_unit: str = Field(min_length=1, max_length=30)
    dimension: str = Field(pattern="^(length|area|volume|mass)$")


class MeasurementConvertResponse(BaseModel):
    value: Decimal
    from_unit: str
    to_unit: str
    dimension: str
    result: Decimal


class MeasurementCreate(BaseModel):
    project_id: int
    property_id: int
    building_id: int | None = None
    title: str = Field(min_length=2, max_length=180)
    calculation_type: str = Field(pattern=f"^({CALCULATION_TYPES})$")
    dimensions: dict[str, Decimal] = Field(min_length=1)
    unit: str = Field(min_length=1, max_length=30)
    dimension_unit: str | None = Field(default=None, min_length=1, max_length=12)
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
    dimension_unit: str
    result: Decimal
    unit: str
    formula_version: str
    formula: str
    assumptions: list[str]
    notes: str | None

    model_config = ConfigDict(from_attributes=True)
