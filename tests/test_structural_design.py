from decimal import Decimal

import pytest

from services.structural_design import nbc105_2025_load_combinations


def test_nbc105_parallel_load_combinations_and_occupancy_factor():
    result = nbc105_2025_load_combinations(
        dead=Decimal("100"), live=Decimal("40"), earthquake_x=Decimal("25"),
        snow=Decimal("10"), storage_occupancy=False,
    )
    assert result["lambda"] == Decimal("0.3")
    by_name = {item["name"]: item["effect"] for item in result["combinations"]}
    assert by_name["Gravity ULS"] == Decimal("180.0")
    assert by_name["Gravity + Snow"] == Decimal("152.0")
    assert by_name["Seismic + E"] == Decimal("137.0")
    assert by_name["Stability − E"] == Decimal("65.0")
    assert result["clause"] == "NBC 105:2025, 3.6.1–3.6.3"


def test_nbc105_storage_lambda_and_nonparallel_directional_effects():
    result = nbc105_2025_load_combinations(
        dead=100, live=50, earthquake_x=20, earthquake_y=10,
        storage_occupancy=True, non_parallel_system=True,
    )
    assert result["lambda"] == Decimal("0.6")
    assert len(result["combinations"]) == 17
    assert any("0.3Ey" in item["expression"] for item in result["combinations"])


def test_nbc105_rejects_negative_gravity_action():
    with pytest.raises(ValueError, match="non-negative"):
        nbc105_2025_load_combinations(dead=-1, live=2)