from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text
from sqlalchemy.sql import func

from database.connection import Base


class Calculation(Base):
    """Standalone saved calculation; project/property links are optional."""
    __tablename__ = "calculations"

    # The primary key already has a database index; avoid a redundant second index.
    id = Column(Integer, primary_key=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(180), nullable=False)
    category = Column(String(40), nullable=False, default="quantity", server_default="quantity")
    calculation_type = Column(String(60), nullable=False)
    dimensions = Column(JSON, nullable=False)
    dimension_unit = Column(String(12), nullable=False, default="m", server_default="m")
    result = Column(Numeric(18, 6), nullable=False)
    result_unit = Column(String(30), nullable=False)
    formula_version = Column(String(20), nullable=False)
    notes = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)