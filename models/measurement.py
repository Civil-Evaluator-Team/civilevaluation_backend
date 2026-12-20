from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text
from sqlalchemy.sql import func

from database.connection import Base
from services.measurement_service import calculation_assumptions, formula_description


class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(180), nullable=False)
    calculation_type = Column(String(60), nullable=False)
    dimensions = Column(JSON, nullable=False)
    dimension_unit = Column(String(12), nullable=False, default="m", server_default="m")
    result = Column(Numeric(18, 6), nullable=False)
    unit = Column(String(30), nullable=False)
    formula_version = Column(String(20), nullable=False, default="1.0", server_default="1.0")
    notes = Column(Text, nullable=True)
    measured_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    measured_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    @property
    def formula(self):
        return formula_description(self.calculation_type)

    @property
    def assumptions(self):
        return calculation_assumptions(self.calculation_type)