from decimal import Decimal, InvalidOperation, ROUND_CEILING, localcontext

FORMULA_VERSION = "2.2"
PI = Decimal("3.1415926535897932384626433832795028841971")
SIX_PLACES = Decimal("0.000001")

FORMULA_DESCRIPTIONS = {
    "length": "Length × quantity",
    "rectangle_area": "Length × width",
    "triangle_area": "Base × height ÷ 2",
    "heron_triangle_area": "√[s(s−a)(s−b)(s−c)], where s=(a+b+c)÷2",
    "circle_area": "π × radius²",
    "trapezoid_area": "(Parallel side A + parallel side B) × height ÷ 2",
    "rectangular_volume": "Length × width × height/depth",
    "excavation_volume": "Length × width × excavation depth",
    "average_end_area_volume": "Length × (start area + end area) ÷ 2",
    "prismoidal_volume": "Length × (start area + 4 × mid area + end area) ÷ 6",
    "concrete_volume": "Length × width × concrete depth",
    "rectangle_perimeter": "2 × (length + width)",
    "circle_circumference": "2 × π × radius",
    "wall_area": "(Length × height − opening area) × number of faces",
    "plaster_area": "(Length × height − opening area) × number of plastered faces",
    "brickwork_volume": "(Length × height − opening area) × wall thickness",
    "brick_count": "Ceiling[(net wall area ÷ brick module face area) × (1 + waste%)]",
    "steel_bar_weight": "(bar diameter in mm squared ÷ 162) × bar length in metres × quantity",
    "paint_litres": "Area in m² ÷ coverage (m²/L) × coats × (1 + waste%)",
    "beam_udl_moment": "w × L² ÷ 8 (simply supported beam, full-span uniformly distributed load)",
    "column_axial_stress": "P ÷ A (concentric axial load; N/mm² = MPa)",
    "beam_udl_shear": "w × L ÷ 2 (simply supported beam, full-span uniformly distributed load)",
    "column_reinforcement_ratio": "Aₛ ÷ A_g × 100",
}

ALLOWED_DIMENSION_KEYS = {
    "length": {"length", "quantity"},
    "rectangle_area": {"length", "width"},
    "triangle_area": {"base", "height"},
    "heron_triangle_area": {"a", "b", "c"},
    "circle_area": {"radius"},
    "trapezoid_area": {"parallel_a", "parallel_b", "height"},
    "rectangular_volume": {"length", "width", "depth", "height"},
    "excavation_volume": {"length", "width", "depth", "height"},
    "average_end_area_volume": {"length", "area_start", "area_end"},
    "prismoidal_volume": {"length", "area_start", "area_mid", "area_end"},
    "concrete_volume": {"length", "width", "depth", "height"},
    "rectangle_perimeter": {"length", "width"},
    "circle_circumference": {"radius"},
    "wall_area": {"length", "height", "opening_area", "faces"},
    "plaster_area": {"length", "height", "opening_area", "faces"},
    "brickwork_volume": {"length", "height", "thickness", "opening_area"},
    "brick_count": {"length", "height", "brick_length", "brick_height", "mortar_joint", "opening_area", "waste_percent"},
    "steel_bar_weight": {"diameter_mm", "length_m", "quantity"},
    "paint_litres": {"area", "coverage_m2_per_litre", "coats", "waste_percent"},
    "beam_udl_moment": {"span_m", "udl_kn_per_m"},
    "column_axial_stress": {"axial_load_kn", "area_mm2"},
    "beam_udl_shear": {"span_m", "udl_kn_per_m"},
    "column_reinforcement_ratio": {"steel_area_mm2", "gross_area_mm2"},
}


def formula_description(calculation_type: str) -> str:
    return FORMULA_DESCRIPTIONS.get(calculation_type, "")


def calculation_assumptions(calculation_type: str) -> list[str]:
    common = ["All like-dimension inputs in one calculation must use the declared dimension_unit.",
              "Results are rounded to six decimal places."]
    specific = {
        "brick_count": ["Mortar joint defaults to 10 mm (converted to dimension_unit).", "Waste defaults to 5%; brick count rounds up to a whole piece."],
        "steel_bar_weight": ["Uses the common site-estimating approximation d²/162; diameter_mm is in mm and length_m is in metres."],
        "average_end_area_volume": ["Cross-sectional areas use dimension_unit squared; length uses dimension_unit. Suitable for average-end-area earthwork estimates."],
        "prismoidal_volume": ["Cross-sectional areas use dimension_unit squared; length uses dimension_unit. Requires start, mid-section and end areas; use only when the mid-section is representative."],
        "paint_litres": ["Coverage is supplied in m² per litre; coats default to one and waste defaults to zero."],
        "beam_udl_moment": ["Assumes a prismatic simply supported beam, constant full-span UDL, linear-elastic behaviour and ideal pin/roller supports.", "Returns the maximum positive sagging moment only; does not check shear, deflection, stability, reinforcement, load combinations or code requirements."],
        "column_axial_stress": ["Assumes concentric axial compression uniformly distributed over the supplied gross area.", "Does not check slenderness, eccentricity, buckling, confinement, reinforcement, material strengths or design-code requirements."],
        "beam_udl_shear": ["Assumes a prismatic simply supported beam, constant full-span UDL and ideal pin/roller supports.", "Returns support reaction / maximum absolute shear only; does not check shear capacity, stirrups, deflection, stability or code requirements."],
        "column_reinforcement_ratio": ["Calculates the supplied longitudinal steel area as a percentage of gross concrete section area.", "Does not verify minimum/maximum reinforcement limits, bar arrangement, spacing, cover, confinement, lap or seismic detailing; check the governing design code."],
        "wall_area": ["Opening area is deducted once per face; faces defaults to one."],
        "plaster_area": ["Opening area is deducted once per face; faces defaults to one."],
        "brickwork_volume": ["Opening area is deducted from the wall face before multiplying by thickness."],
    }
    return common + specific.get(calculation_type, [])

# Factors convert each unit to the SI base unit for its dimension.
UNIT_FACTORS: dict[str, dict[str, Decimal]] = {
    "length": {
        "m": Decimal("1"), "metre": Decimal("1"), "meter": Decimal("1"),
        "mm": Decimal("0.001"), "cm": Decimal("0.01"), "km": Decimal("1000"),
        "ft": Decimal("0.3048"), "feet": Decimal("0.3048"),
        "in": Decimal("0.0254"), "inch": Decimal("0.0254"),
    },
    "area": {
        "m2": Decimal("1"), "sqm": Decimal("1"), "m²": Decimal("1"),
        "mm2": Decimal("0.000001"), "cm2": Decimal("0.0001"),
        "km2": Decimal("1000000"),
        "ft2": Decimal("0.09290304"), "sqft": Decimal("0.09290304"),
        "in2": Decimal("0.00064516"), "acre": Decimal("4046.8564224"),
        "hectare": Decimal("10000"), "ha": Decimal("10000"),
        # Common Nepal cadastral units. Verify legal valuation inputs against the
        # relevant Survey Office/Land Revenue record; local records take precedence.
        "ropani": Decimal("508.73704704"), "aana": Decimal("31.79606544"),
        "paisa": Decimal("7.94901636"), "daam": Decimal("1.98725409"),
        "bigha": Decimal("6772.631616"), "kattha": Decimal("338.6315808"),
        "dhur": Decimal("16.93157904"),
    },
    "volume": {
        "m3": Decimal("1"), "cum": Decimal("1"), "m³": Decimal("1"),
        "cm3": Decimal("0.000001"), "mm3": Decimal("0.000000001"),
        "km3": Decimal("1000000000"),
        "in3": Decimal("0.000016387064"), "litre": Decimal("0.001"),
        "liter": Decimal("0.001"), "l": Decimal("0.001"),
        "ft3": Decimal("0.028316846592"), "cft": Decimal("0.028316846592"),
    },
    "mass": {
        "kg": Decimal("1"), "tonne": Decimal("1000"), "t": Decimal("1000"),
        "g": Decimal("0.001"), "lb": Decimal("0.45359237"),
    },
}

UNIT_ALIASES = {
    "meters": "m", "metres": "m", "meter": "m", "metre": "m",
    "feet": "ft", "foot": "ft", "sq ft": "sqft", "sqft": "sqft",
    "square feet": "sqft", "square foot": "sqft", "square metres": "m2",
    "square meters": "m2", "square metre": "m2", "square meter": "m2",
    "m^2": "m2", "ft^2": "ft2", "sq m": "sqm", "m^3": "m3",
    "ft^3": "ft3", "cubic feet": "ft3", "cubic metre": "m3",
    "cubic meter": "m3", "liters": "litre", "litres": "litre",
    "square kilometre": "km2", "square kilometers": "km2",
    "square kilometres": "km2", "km^2": "km2",
    "cubic kilometre": "km3", "cubic kilometers": "km3",
    "cubic kilometres": "km3", "km^3": "km3",
}


def normalize_unit(unit: str) -> str:
    key = str(unit).strip().lower().replace("²", "2").replace("³", "3")
    return UNIT_ALIASES.get(key, key)


def convert_unit(value: Decimal | str | int, from_unit: str, to_unit: str, dimension: str) -> Decimal:
    """Convert a value between units of the same physical dimension."""
    source = normalize_unit(from_unit)
    target = normalize_unit(to_unit)
    if dimension not in UNIT_FACTORS:
        raise ValueError("Unsupported unit dimension")
    factors = UNIT_FACTORS[dimension]
    if source not in factors or target not in factors:
        raise ValueError(f"Unsupported {dimension} unit conversion: {from_unit} to {to_unit}")
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise ValueError("Value must be a finite number")
    with localcontext() as context:
        context.prec = 32
        return ((amount * factors[source]) / factors[target]).quantize(SIX_PLACES)


def infer_dimension_unit(result_unit: str | None, calculation_type: str) -> str:
    """Infer the input length unit from a legacy result-unit field."""
    if not result_unit:
        return "m"
    normalized = normalize_unit(result_unit)
    if normalized in UNIT_FACTORS["length"]:
        return normalized
    if normalized in UNIT_FACTORS["area"]:
        if normalized in {"sqft", "ft2"}:
            return "ft"
        if normalized in {"mm2", "cm2", "km2", "in2"}:
            return normalized[:-1]
        if normalized in {"acre", "hectare", "ha", "ropani", "aana", "paisa", "daam", "bigha", "kattha", "dhur"}:
            return "m"
        return "m"
    if normalized in UNIT_FACTORS["volume"]:
        if normalized in {"ft3", "cft"}:
            return "ft"
        if normalized in {"mm3", "cm3", "km3", "in3"}:
            return normalized[:-1]
        return "m"
    return "m"


def result_unit_for(calculation_type: str, dimension_unit: str = "m") -> str:
    unit = normalize_unit(dimension_unit)
    if calculation_type in {"length"}:
        return unit
    if calculation_type in {"rectangle_perimeter", "circle_circumference"}:
        return {"m": "m", "ft": "ft", "mm": "mm", "cm": "cm", "km": "km", "in": "in"}.get(unit, f"{unit}")
    if calculation_type in {
        "rectangle_area", "triangle_area", "circle_area", "trapezoid_area",
        "heron_triangle_area", "wall_area", "plaster_area",
    }:
        return {"m": "m2", "ft": "ft2", "mm": "mm2", "cm": "cm2", "in": "in2"}.get(unit, f"{unit}2")
    if calculation_type in {"rectangular_volume", "excavation_volume", "concrete_volume", "brickwork_volume", "average_end_area_volume", "prismoidal_volume"}:
        return {"m": "m3", "ft": "ft3", "mm": "mm3", "cm": "cm3", "in": "in3"}.get(unit, f"{unit}3")
    if calculation_type == "steel_bar_weight":
        return "kg"
    if calculation_type == "brick_count":
        return "pcs"
    if calculation_type == "paint_litres":
        return "litre"
    if calculation_type == "beam_udl_moment":
        return "kN·m"
    if calculation_type == "column_axial_stress":
        return "MPa"
    if calculation_type == "beam_udl_shear":
        return "kN"
    if calculation_type == "column_reinforcement_ratio":
        return "%"
    return unit


def calculate_measurement(
    calculation_type: str,
    dimensions: dict[str, Decimal],
    dimension_unit: str = "m",
) -> Decimal:
    """Calculate geometry and common construction take-off quantities.

    All like-dimension geometry inputs must use dimension_unit. Structural-analysis
    tools declare their units explicitly in their input keys and assumptions. Area inputs such as opening_area
    must use the corresponding squared unit. No automatic waste, laps, bulking,
    shrinkage, or BOQ deduction rules are applied unless an explicit input exists.
    """
    unit = normalize_unit(dimension_unit)
    if unit not in UNIT_FACTORS["length"]:
        raise ValueError(f"Unsupported dimension unit: {dimension_unit}")

    try:
        values = {key: Decimal(str(value)) for key, value in dimensions.items()}
    except (InvalidOperation, TypeError, ValueError) as error:
        raise ValueError("All dimensions must be valid numbers") from error

    if any(not value.is_finite() for value in values.values()):
        raise ValueError("Dimensions must be finite numbers")
    if calculation_type not in ALLOWED_DIMENSION_KEYS:
        raise ValueError("Unsupported calculation type")
    unexpected = set(values) - ALLOWED_DIMENSION_KEYS[calculation_type]
    if unexpected:
        raise ValueError(f"Unexpected dimension(s) for {calculation_type}: {', '.join(sorted(unexpected))}")

    def required(*keys: str) -> list[Decimal]:
        missing = [key for key in keys if key not in values]
        if missing:
            raise ValueError(f"Missing dimension(s): {', '.join(missing)}")
        result = [values[key] for key in keys]
        if any(value <= 0 for value in result):
            raise ValueError("Dimensions must be greater than zero")
        return result

    def optional_nonnegative(key: str, default: str = "0") -> Decimal:
        value = values.get(key, Decimal(default))
        if value < 0:
            raise ValueError(f"{key} cannot be negative")
        return value

    with localcontext() as context:
        context.prec = 32
        if calculation_type == "length":
            distance, = required("length")
            quantity = values.get("quantity", Decimal("1"))
            if quantity <= 0 or quantity != quantity.to_integral_value():
                raise ValueError("quantity must be a positive whole number")
            result = distance * quantity
        elif calculation_type == "rectangle_area":
            length, width = required("length", "width")
            result = length * width
        elif calculation_type == "triangle_area":
            base, height = required("base", "height")
            result = base * height / Decimal("2")
        elif calculation_type == "heron_triangle_area":
            a, b, c = required("a", "b", "c")
            if a + b <= c or a + c <= b or b + c <= a:
                raise ValueError("Triangle sides must satisfy the triangle inequality")
            semi = (a + b + c) / Decimal("2")
            result = (semi * (semi - a) * (semi - b) * (semi - c)).sqrt()
        elif calculation_type == "circle_area":
            radius, = required("radius")
            result = PI * radius * radius
        elif calculation_type == "trapezoid_area":
            parallel_a, parallel_b, height = required("parallel_a", "parallel_b", "height")
            result = (parallel_a + parallel_b) * height / Decimal("2")
        elif calculation_type in {"rectangular_volume", "excavation_volume", "concrete_volume"}:
            if "depth" in values and "height" in values:
                raise ValueError("Provide either depth or legacy height, not both")
            depth_key = "depth" if "depth" in values else "height"
            length, width, depth = required("length", "width", depth_key)
            result = length * width * depth
        elif calculation_type == "average_end_area_volume":
            length, area_start, area_end = required("length", "area_start", "area_end")
            result = length * (area_start + area_end) / Decimal("2")
        elif calculation_type == "prismoidal_volume":
            length, area_start, area_mid, area_end = required(
                "length", "area_start", "area_mid", "area_end"
            )
            result = length * (area_start + Decimal("4") * area_mid + area_end) / Decimal("6")
        elif calculation_type == "rectangle_perimeter":
            length, width = required("length", "width")
            result = Decimal("2") * (length + width)
        elif calculation_type == "circle_circumference":
            radius, = required("radius")
            result = Decimal("2") * PI * radius
        elif calculation_type in {"wall_area", "plaster_area"}:
            length, height = required("length", "height")
            faces = values.get("faces", Decimal("1"))
            if faces <= 0 or faces != faces.to_integral_value():
                raise ValueError("faces must be a positive whole number")
            gross_area = length * height
            openings = optional_nonnegative("opening_area")
            if openings >= gross_area:
                raise ValueError("Opening area must be smaller than the gross wall area")
            result = (gross_area - openings) * faces
        elif calculation_type == "brickwork_volume":
            length, height, thickness = required("length", "height", "thickness")
            gross_area = length * height
            openings = optional_nonnegative("opening_area")
            if openings >= gross_area:
                raise ValueError("Opening area must be smaller than the gross wall area")
            result = (gross_area - openings) * thickness
        elif calculation_type == "brick_count":
            length, height, brick_length, brick_height = required(
                "length", "height", "brick_length", "brick_height"
            )
            default_joint = convert_unit(Decimal("0.01"), "m", unit, "length")
            joint = optional_nonnegative("mortar_joint", str(default_joint))
            if joint <= 0:
                raise ValueError("mortar_joint must be greater than zero")
            waste = optional_nonnegative("waste_percent", "5")
            if waste > 100:
                raise ValueError("waste_percent cannot exceed 100")
            gross_area = length * height
            openings = optional_nonnegative("opening_area")
            if openings >= gross_area:
                raise ValueError("Opening area must be smaller than the gross wall area")
            module_area = (brick_length + joint) * (brick_height + joint)
            count = ((gross_area - openings) / module_area) * (Decimal("1") + waste / Decimal("100"))
            result = count.to_integral_value(rounding=ROUND_CEILING)
        elif calculation_type == "steel_bar_weight":
            diameter_mm, bar_length, = required("diameter_mm", "length_m")
            quantity = values.get("quantity", Decimal("1"))
            if quantity <= 0 or quantity != quantity.to_integral_value():
                raise ValueError("quantity must be a positive whole number")
            # Common site-estimating approximation: mass (kg) = d(mm)^2 / 162 * L(m).
            result = (diameter_mm * diameter_mm / Decimal("162")) * bar_length * quantity
        elif calculation_type == "paint_litres":
            area, coverage, = required("area", "coverage_m2_per_litre")
            coats = values.get("coats", Decimal("1"))
            if coats <= 0 or coats != coats.to_integral_value():
                raise ValueError("coats must be a positive whole number")
            waste = optional_nonnegative("waste_percent")
            if waste > 100:
                raise ValueError("waste_percent cannot exceed 100")
            area_unit = result_unit_for("wall_area", unit)
            area_m2 = convert_unit(area, area_unit, "m2", "area")
            result = (area_m2 / coverage) * coats * (Decimal("1") + waste / Decimal("100"))
        elif calculation_type == "beam_udl_moment":
            span, udl = required("span_m", "udl_kn_per_m")
            # The UI explicitly requires metres and kN/m, independent of dimension_unit.
            result = udl * span * span / Decimal("8")
        elif calculation_type == "column_axial_stress":
            axial_load, gross_area = required("axial_load_kn", "area_mm2")
            # kN × 1000 / mm² = N/mm² = MPa.
            result = axial_load * Decimal("1000") / gross_area
        elif calculation_type == "beam_udl_shear":
            span, udl = required("span_m", "udl_kn_per_m")
            result = udl * span / Decimal("2")
        elif calculation_type == "column_reinforcement_ratio":
            steel_area, gross_area = required("steel_area_mm2", "gross_area_mm2")
            if steel_area >= gross_area:
                raise ValueError("Longitudinal steel area must be smaller than gross section area")
            result = steel_area / gross_area * Decimal("100")
        else:
            raise ValueError("Unsupported calculation type")

        return result.quantize(SIX_PLACES)
