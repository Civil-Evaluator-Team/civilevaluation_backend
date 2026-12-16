from decimal import Decimal

import pytest

from services.measurement_service import calculate_measurement


def test_rectangle_area():
    assert calculate_measurement("rectangle_area", {"length": Decimal("12"), "width": Decimal("8")}) == Decimal("96.000000")


def test_triangle_area():
    assert calculate_measurement("triangle_area", {"base": Decimal("10"), "height": Decimal("6")}) == Decimal("30.000000")


def test_rectangular_volume():
    assert calculate_measurement("rectangular_volume", {"length": Decimal("5"), "width": Decimal("4"), "height": Decimal("3")}) == Decimal("60.000000")


def test_circle_area():
    result = calculate_measurement("circle_area", {"radius": Decimal("1")})
    assert result == Decimal("3.141593")


def test_missing_or_non_positive_dimensions_are_rejected():
    with pytest.raises(ValueError, match="Missing dimension"):
        calculate_measurement("rectangle_area", {"length": Decimal("4")})
    with pytest.raises(ValueError, match="greater than zero"):
        calculate_measurement("rectangle_area", {"length": Decimal("4"), "width": Decimal("0")})