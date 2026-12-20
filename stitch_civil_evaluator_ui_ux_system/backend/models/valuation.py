from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.sql import func

from database.connection import Base


class ValuationRecord(Base):
    __tablename__ = "valuation_records"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, index=True)
    valuation_date = Column(Date, nullable=False)
    method = Column(String(100), nullable=False)
    status = Column(String(30), nullable=False, default="draft", server_default="draft")
    land_value = Column(Numeric(18, 2), nullable=False)
    building_value = Column(Numeric(18, 2), nullable=False)
    total_value = Column(Numeric(18, 2), nullable=False)
    currency = Column(String(8), nullable=False, default="NPR", server_default="NPR")
    annual_depreciation_percent = Column(Numeric(7, 3), nullable=False)
    max_depreciation_percent = Column(Numeric(7, 3), nullable=False)
    prepared_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class ValuationItem(Base):
    __tablename__ = "valuation_items"

    id = Column(Integer, primary_key=True, index=True)
    valuation_record_id = Column(Integer, ForeignKey("valuation_records.id", ondelete="CASCADE"), nullable=False, index=True)
    component = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    quantity = Column(Numeric(18, 4), nullable=False)
    unit = Column(String(30), nullable=False)
    rate = Column(Numeric(18, 4), nullable=False)
    gross_value = Column(Numeric(18, 2), nullable=False)
    depreciation_percent = Column(Numeric(7, 3), nullable=False, default=0, server_default="0")
    net_value = Column(Numeric(18, 2), nullable=False)


class CostRecord(Base):
    __tablename__ = "cost_records"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="SET NULL"), nullable=True, index=True)
    category = Column(String(80), nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    currency = Column(String(8), nullable=False, default="NPR", server_default="NPR")
    cost_date = Column(Date, nullable=False)
    description = Column(Text, nullable=True)
    recorded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False, index=True)
    sale_date = Column(Date, nullable=False)
    asking_price = Column(Numeric(18, 2), nullable=True)
    sale_price = Column(Numeric(18, 2), nullable=False)
    acquisition_cost = Column(Numeric(18, 2), nullable=False, default=0, server_default="0")
    transaction_cost = Column(Numeric(18, 2), nullable=False, default=0, server_default="0")
    currency = Column(String(8), nullable=False, default="NPR", server_default="NPR")
    status = Column(String(30), nullable=False, default="completed", server_default="completed")
    notes = Column(Text, nullable=True)
    recorded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    @property
    def profit_loss(self):
        return self.sale_price - self.acquisition_cost - self.transaction_cost