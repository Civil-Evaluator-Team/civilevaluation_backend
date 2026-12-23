from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database.connection import Base


class Building(Base):
    __tablename__ = "buildings"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(180), nullable=False)
    building_type = Column(String(60), nullable=True)
    usage = Column(String(80), nullable=True)
    construction_year = Column(Integer, nullable=True)
    structure_type = Column(String(80), nullable=True)
    foundation_material = Column(String(100), nullable=True)
    roof_material = Column(String(100), nullable=True)
    wall_material = Column(String(100), nullable=True)
    condition = Column(String(40), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    property = relationship("Property", back_populates="buildings")
    floors = relationship("BuildingFloor", back_populates="building", cascade="all, delete-orphan")


class BuildingFloor(Base):
    __tablename__ = "building_floors"

    id = Column(Integer, primary_key=True, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id", ondelete="CASCADE"), nullable=False, index=True)
    floor_label = Column(String(60), nullable=False)
    floor_number = Column(Integer, nullable=False)
    floor_area = Column(Numeric(14, 2), nullable=True)
    area_unit = Column(String(30), nullable=True, default="sqft", server_default="sqft")
    use_type = Column(String(80), nullable=True)
    notes = Column(Text, nullable=True)

    building = relationship("Building", back_populates="floors")