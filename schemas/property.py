from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PropertyLocationCreate(BaseModel):
    country: str = Field(default="Nepal", max_length=100)
    province: str | None = Field(default=None, max_length=120)
    district: str | None = Field(default=None, max_length=120)
    municipality: str | None = Field(default=None, max_length=160)
    ward: str | None = Field(default=None, max_length=30)
    tole: str | None = Field(default=None, max_length=160)
    latitude: Decimal | None = Field(default=None, ge=Decimal("-90"), le=Decimal("90"))
    longitude: Decimal | None = Field(default=None, ge=Decimal("-180"), le=Decimal("180"))
    parcel_number: str | None = Field(default=None, max_length=100)
    map_sheet_number: str | None = Field(default=None, max_length=100)


class PropertyCreate(BaseModel):
    project_id: int
    property_code: str | None = Field(default=None, max_length=60)
    name: str = Field(min_length=2, max_length=180)
    property_type: str = Field(default="land", pattern="^(land|residential|commercial|industrial|mixed_use|other)$")
    ownership_status: str | None = Field(default=None, max_length=40)
    land_use: str | None = Field(default=None, max_length=80)
    area: Decimal | None = Field(default=None, gt=0, max_digits=14, decimal_places=2)
    area_unit: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=500)
    notes: str | None = None
    location: PropertyLocationCreate | None = None


class PropertyLocationResponse(PropertyLocationCreate):
    id: int
    property_id: int
    model_config = ConfigDict(from_attributes=True)


class PropertyResponse(BaseModel):
    id: int
    organization_id: int
    project_id: int
    property_code: str | None
    name: str
    property_type: str
    ownership_status: str | None
    land_use: str | None
    area: Decimal | None
    area_unit: str | None
    address: str | None
    notes: str | None
    status: str
    location: PropertyLocationResponse | None

    model_config = ConfigDict(from_attributes=True)