from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func

from database.connection import Base


class Inspection(Base):
    __tablename__ = "inspections"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id", ondelete="SET NULL"), nullable=True, index=True)
    inspector_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    inspection_date = Column(Date, nullable=False)
    status = Column(String(30), nullable=False, default="draft", server_default="draft")
    overall_condition = Column(String(30), nullable=True)
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Observation(Base):
    __tablename__ = "observations"

    id = Column(Integer, primary_key=True, index=True)
    inspection_id = Column(Integer, ForeignKey("inspections.id", ondelete="CASCADE"), nullable=False, index=True)
    component = Column(String(100), nullable=False)
    defect_type = Column(String(100), nullable=False)
    severity = Column(String(30), nullable=False, default="moderate", server_default="moderate")
    description = Column(Text, nullable=False)
    recommendation = Column(Text, nullable=True)
    location_reference = Column(String(180), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)