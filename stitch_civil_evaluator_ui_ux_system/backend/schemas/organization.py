from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    legal_name: str | None = Field(default=None, max_length=220)
    registration_number: str | None = Field(default=None, max_length=100)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    address: str | None = Field(default=None, max_length=500)


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    legal_name: str | None = Field(default=None, max_length=220)
    registration_number: str | None = Field(default=None, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    address: str | None = Field(default=None, max_length=500)


class OrganizationResponse(BaseModel):
    id: int
    name: str
    legal_name: str | None
    registration_number: str | None
    email: str | None
    phone: str | None
    address: str | None
    role: str

    model_config = ConfigDict(from_attributes=True)


class OrganizationMemberAdd(BaseModel):
    email: EmailStr
    role: Literal["admin", "project_manager", "engineer", "evaluator", "report_officer", "viewer"] = "evaluator"


class OrganizationMemberUpdate(BaseModel):
    role: Literal["admin", "project_manager", "engineer", "evaluator", "report_officer", "viewer"]


class OrganizationMemberResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: EmailStr
    role: str
    status: str
    joined_at: datetime


class OrganizationDashboardResponse(BaseModel):
    organization_id: int
    projects: int
    properties: int
    buildings: int
    inspections: int
    valuations: int
    reports: int