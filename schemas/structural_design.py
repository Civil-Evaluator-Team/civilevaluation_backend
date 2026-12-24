from decimal import Decimal

from pydantic import BaseModel, Field


class NBCLoadCombinationRequest(BaseModel):
    dead: Decimal = Field(ge=0)
    live: Decimal = Field(ge=0)
    earthquake_x: Decimal = Decimal("0")
    earthquake_y: Decimal = Decimal("0")
    snow: Decimal = Field(default=Decimal("0"), ge=0)
    liquid_pressure: Decimal = Field(default=Decimal("0"), ge=0)
    earth_pressure: Decimal = Field(default=Decimal("0"), ge=0)
    storage_occupancy: bool = False
    non_parallel_system: bool = False
    vertical_seismic_z: Decimal | None = Field(default=None, ge=0)