import pytest
from pydantic import ValidationError

from schemas.organization import OrganizationCreate


def test_valid_organization():
    organization = OrganizationCreate(
        name="Apex Engineering Consultants",
        registration_number="REG-001",
        email="office@example.com",
    )
    assert organization.name == "Apex Engineering Consultants"


def test_organization_name_is_required():
    with pytest.raises(ValidationError):
        OrganizationCreate(name="A")


def test_organization_optional_fields_can_be_omitted():
    organization = OrganizationCreate(name="Civil Evaluator Engineering")
    assert organization.phone is None
