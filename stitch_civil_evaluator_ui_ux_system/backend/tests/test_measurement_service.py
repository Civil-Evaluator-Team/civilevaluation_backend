from decimal import Decimal

import pytest

from services.measurement_service import (
    calculate_measurement,
    convert_unit,
    infer_dimension_unit,
    result_unit_for,
)


def test_rectangle_area():
    assert calculate_measurement("rectangle_area", {"length": Decimal("12"), "width": Decimal("8")}) == Decimal("96.000000")


def test_triangle_area():
    assert calculate_measurement("triangle_area", {"base": Decimal("10"), "height": Decimal("6")}) == Decimal("30.000000")


def test_rectangular_volume_accepts_legacy_height_dimension():
    assert calculate_measurement("rectangular_volume", {"length": Decimal("5"), "width": Decimal("4"), "height": Decimal("3")}) == Decimal("60.000000")


def test_circle_area():
    assert calculate_measurement("circle_area", {"radius": Decimal("1")}) == Decimal("3.141593")


def test_missing_or_non_positive_dimensions_are_rejected():
    with pytest.raises(ValueError, match="Missing dimension"):
        calculate_measurement("rectangle_area", {"length": Decimal("4")})
    with pytest.raises(ValueError, match="greater than zero"):
        calculate_measurement("rectangle_area", {"length": Decimal("4"), "width": Decimal("0")})


def test_unrecognized_dimensions_are_rejected_instead_of_silently_ignored():
    with pytest.raises(ValueError, match="Unexpected dimension"):
        calculate_measurement("rectangle_area", {"length": 4, "width": 3, "depth": 2})


def test_volume_rejects_ambiguous_depth_and_legacy_height():
    with pytest.raises(ValueError, match="either depth or legacy height"):
        calculate_measurement("concrete_volume", {"length": 4, "width": 3, "depth": 2, "height": 2})


def test_count_and_coat_inputs_must_be_whole_numbers():
    with pytest.raises(ValueError, match="positive whole number"):
        calculate_measurement("steel_bar_weight", {"diameter_mm": 12, "length_m": 10, "quantity": 1.5})
    with pytest.raises(ValueError, match="positive whole number"):
        calculate_measurement("paint_litres", {"area": 20, "coverage_m2_per_litre": 10, "coats": 1.5})


def test_heron_triangle_area():
    assert calculate_measurement("heron_triangle_area", {"a": 3, "b": 4, "c": 5}) == Decimal("6.000000")


def test_heron_rejects_impossible_triangle():
    with pytest.raises(ValueError, match="triangle inequality"):
        calculate_measurement("heron_triangle_area", {"a": 1, "b": 2, "c": 8})


def test_unit_aware_area_and_volume():
    assert calculate_measurement("rectangle_area", {"length": 10, "width": 10}, "ft") == Decimal("100.000000")
    assert result_unit_for("rectangle_area", "ft") == "ft2"
    assert calculate_measurement("concrete_volume", {"length": 2, "width": 3, "depth": 0.25}) == Decimal("1.500000")


def test_excavation_volume_and_wall_openings():
    assert calculate_measurement("excavation_volume", {"length": 2, "width": 1.5, "depth": 1}) == Decimal("3.000000")
    assert calculate_measurement("wall_area", {"length": 5, "height": 3, "opening_area": 2}) == Decimal("13.000000")
    assert calculate_measurement("plaster_area", {"length": 5, "height": 3, "opening_area": 2, "faces": 2}) == Decimal("26.000000")


def test_average_end_area_volume():
    assert calculate_measurement(
        "average_end_area_volume", {"length": 5, "area_start": 10, "area_end": 14}
    ) == Decimal("60.000000")
    assert result_unit_for("average_end_area_volume", "m") == "m3"


def test_prismoidal_volume():
    assert calculate_measurement(
        "prismoidal_volume", {"length": 5, "area_start": 10, "area_mid": 12, "area_end": 14}
    ) == Decimal("60.000000")
    assert result_unit_for("prismoidal_volume", "m") == "m3"


def test_prismoidal_volume_requires_mid_section_and_rejects_extra_dimensions():
    with pytest.raises(ValueError, match="Missing dimension.*area_mid"):
        calculate_measurement("prismoidal_volume", {"length": 5, "area_start": 10, "area_end": 14})
    with pytest.raises(ValueError, match="Unexpected dimension"):
        calculate_measurement("prismoidal_volume", {"length": 5, "area_start": 10, "area_mid": 12, "area_end": 14, "width": 2})


def test_brickwork_volume_and_brick_count():
    assert calculate_measurement("brickwork_volume", {"length": 5, "height": 3, "thickness": 0.23, "opening_area": 2}) == Decimal("2.990000")
    count = calculate_measurement("brick_count", {"length": 5, "height": 3, "brick_length": 0.19, "brick_height": 0.09, "mortar_joint": 0.01, "waste_percent": 0})
    assert count == Decimal("750.000000")


def test_steel_bar_weight_uses_metric_length_and_diameter():
    assert calculate_measurement("steel_bar_weight", {"diameter_mm": 12, "length_m": 10, "quantity": 2}) == Decimal("17.777778")


def test_paint_litres_converts_area_to_square_metres():
    assert calculate_measurement("paint_litres", {"area": 107.639104, "coverage_m2_per_litre": 10, "coats": 2}, "ft") == Decimal("2.000000")


def test_nepal_land_unit_conversions():
    assert convert_unit(1, "ropani", "sqft", "area") == Decimal("5476.000000")
    assert convert_unit(1, "bigha", "kattha", "area") == Decimal("20.000000")
    assert convert_unit(1, "ft", "m", "length") == Decimal("0.304800")


def test_conversion_rejects_mixed_dimensions_and_non_finite_values():
    with pytest.raises(ValueError, match="Unsupported area unit conversion"):
        convert_unit(1, "m", "sqft", "area")
    with pytest.raises(ValueError, match="finite"):
        convert_unit(Decimal("NaN"), "m", "ft", "length")


def test_legacy_output_unit_can_infer_input_unit():
    assert infer_dimension_unit("sqft", "rectangle_area") == "ft"
    assert infer_dimension_unit("cm2", "rectangle_area") == "cm"
    assert infer_dimension_unit("mm2", "rectangle_area") == "mm"
    assert infer_dimension_unit("in2", "rectangle_area") == "in"
    assert infer_dimension_unit("km2", "rectangle_area") == "km"
    assert infer_dimension_unit("cm3", "rectangular_volume") == "cm"
    assert infer_dimension_unit("mm3", "rectangular_volume") == "mm"


def test_square_and_cubic_kilometre_units_are_supported():
    assert convert_unit(1, "km2", "m2", "area") == Decimal("1000000.000000")
    assert convert_unit(1, "km3", "m3", "volume") == Decimal("1000000000.000000")
    assert result_unit_for("rectangle_area", "km") == "km2"
    assert result_unit_for("concrete_volume", "km") == "km3"
