from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProjectCreate(BaseModel):
    project_code: str | None = Field(default=None, max_length=60)
    name: str = Field(min_length=2, max_length=180)
    description: str | None = None
    client_name: str | None = Field(default=None, max_length=180)
    client_email: str | None = Field(default=None, max_length=255)
    client_phone: str | None = Field(default=None, max_length=40)
    status: str = Field(default="planning", pattern="^(planning|active|on_hold|completed|archived)$")
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date")
        return self


class ProjectUpdate(BaseModel):
    project_code: str | None = Field(default=None, max_length=60)
    name: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = None
    client_name: str | None = Field(default=None, max_length=180)
    client_email: str | None = Field(default=None, max_length=255)
    client_phone: str | None = Field(default=None, max_length=40)
    status: str | None = Field(default=None, pattern="^(planning|active|on_hold|completed|archived)$")
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date")
        return self


class ProjectResponse(BaseModel):
    id: int
    organization_id: int
    project_code: str | None
    name: str
    description: str | None
    client_name: str | None
    client_email: str | None
    client_phone: str | None
    status: str
    start_date: date | None
    end_date: date | None
    created_by: int

    model_config = ConfigDict(from_attributes=True)