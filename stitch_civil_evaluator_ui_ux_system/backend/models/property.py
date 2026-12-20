from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database.connection import Base


class Property(Base):
    __tablename__ = "properties"
    __table_args__ = (UniqueConstraint("organization_id", "property_code", name="uq_property_org_code"),)

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    property_code = Column(String(60), nullable=True)
    name = Column(String(180), nullable=False)
    property_type = Column(String(40), nullable=False, default="land", server_default="land")
    ownership_status = Column(String(40), nullable=True)
    land_use = Column(String(80), nullable=True)
    area = Column(Numeric(14, 2), nullable=True)
    area_unit = Column(String(30), nullable=True)
    address = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)
    status = Column(String(30), nullable=False, default="active", server_default="active")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    location = relationship("PropertyLocation", back_populates="property", uselist=False, cascade="all, delete-orphan")
    buildings = relationship("Building", back_populates="property", cascade="all, delete-orphan")


class PropertyLocation(Base):
    __tablename__ = "property_locations"
    __table_args__ = (UniqueConstraint("property_id", name="property_locations_property_id_key"),)

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    country = Column(String(100), nullable=True, default="Nepal", server_default="Nepal")
    province = Column(String(120), nullable=True)
    district = Column(String(120), nullable=True)
    municipality = Column(String(160), nullable=True)
    ward = Column(String(30), nullable=True)
    tole = Column(String(160), nullable=True)
    latitude = Column(Numeric(10, 7), nullable=True)
    longitude = Column(Numeric(10, 7), nullable=True)
    parcel_number = Column(String(100), nullable=True)
    map_sheet_number = Column(String(100), nullable=True)

    property = relationship("Property", back_populates="location")