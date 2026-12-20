from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BuildingCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    building_type: str | None = Field(default=None, max_length=60)
    usage: str | None = Field(default=None, max_length=80)
    construction_year: int | None = Field(default=None, ge=1800, le=2100)
    structure_type: str | None = Field(default=None, max_length=80)
    foundation_material: str | None = Field(default=None, max_length=100)
    roof_material: str | None = Field(default=None, max_length=100)
    wall_material: str | None = Field(default=None, max_length=100)
    condition: str | None = Field(default=None, pattern="^(excellent|good|fair|poor|critical)$")
    notes: str | None = None


class BuildingResponse(BaseModel):
    id: int
    organization_id: int
    property_id: int
    name: str
    building_type: str | None
    usage: str | None
    construction_year: int | None
    structure_type: str | None
    foundation_material: str | None
    roof_material: str | None
    wall_material: str | None
    condition: str | None
    notes: str | None

    model_config = ConfigDict(from_attributes=True)


class BuildingFloorCreate(BaseModel):
    floor_label: str = Field(min_length=1, max_length=60)
    floor_number: int = Field(ge=-2, le=200)
    floor_area: Decimal | None = Field(default=None, gt=0, max_digits=14, decimal_places=2)
    area_unit: str | None = Field(default="sqft", max_length=30)
    use_type: str | None = Field(default=None, max_length=80)
    notes: str | None = None


class BuildingFloorResponse(BuildingFloorCreate):
    id: int
    building_id: int
    model_config = ConfigDict(from_attributes=True)