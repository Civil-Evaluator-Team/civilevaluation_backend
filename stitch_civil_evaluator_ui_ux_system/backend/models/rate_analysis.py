from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text
from sqlalchemy.sql import func

from database.connection import Base


class RateAnalysis(Base):
    __tablename__ = "rate_analyses"

    id = Column(Integer, primary_key=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(180), nullable=False)
    item_description = Column(Text, nullable=False)
    unit = Column(String(30), nullable=False)
    currency = Column(String(8), nullable=False, default="NPR", server_default="NPR")
    resources = Column(JSON, nullable=False)
    overhead_percent = Column(Numeric(7, 3), nullable=False, default=0)
    overhead_amount = Column(Numeric(18, 2), nullable=False)
    profit_percent = Column(Numeric(7, 3), nullable=False, default=0)
    profit_amount = Column(Numeric(18, 2), nullable=False)
    tax_percent = Column(Numeric(7, 3), nullable=False, default=0)
    tax_amount = Column(Numeric(18, 2), nullable=False)
    direct_cost = Column(Numeric(18, 2), nullable=False)
    total_rate = Column(Numeric(18, 2), nullable=False)
    formula_version = Column(String(20), nullable=False)
    notes = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)