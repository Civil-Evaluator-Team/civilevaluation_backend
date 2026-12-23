"""Nepal National Building Code structural-design foundations.

This module deliberately separates seismic load combinations from member
capacity checks. Member design is enabled only after its governing clauses,
material standards and detailing checks have been verified and implemented.
All calculations use Decimal and kN-based inputs.
"""

from decimal import Decimal, InvalidOperation

NBC_110_EDITION = "NBC 110:1994 (Nepal amendments to IS 456:1978)"
NBC_105_EDITION = "NBC 105:2025 (Second Revision)"
DESIGN_ENGINE_VERSION = "0.1.0"


def _d(value: Decimal | int | str, name: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{name} must be a valid number")
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result


def nbc105_2025_load_combinations(
    *, dead: Decimal, live: Decimal, earthquake_x: Decimal = Decimal("0"),
    earthquake_y: Decimal = Decimal("0"), snow: Decimal = Decimal("0"),
    liquid_pressure: Decimal = Decimal("0"), earth_pressure: Decimal = Decimal("0"),
    storage_occupancy: bool = False, non_parallel_system: bool = False,
    vertical_seismic_z: Decimal | None = None,
) -> dict:
    """Return signed NBC 105:2025 combinations from clauses 3.6.1–3.6.3.

    Inputs are unfactored effects in consistent kN/kN·m units. Snow, liquid
    and earth pressure are treated as separate alternative additional actions.
    This function does not generate structural analysis effects.
    """
    values = {
        "DL": _d(dead, "dead"), "LL": _d(live, "live"),
        "Ex": _d(earthquake_x, "earthquake_x"), "Ey": _d(earthquake_y, "earthquake_y"),
        "Sso": _d(snow, "snow"), "Slp": _d(liquid_pressure, "liquid_pressure"),
        "Sep": _d(earth_pressure, "earth_pressure"),
    }
    if any(v < 0 for k, v in values.items() if k in {"DL", "LL", "Sso", "Slp", "Sep"}):
        raise ValueError("Dead, live, snow, liquid and earth actions must be non-negative magnitudes")
    lam = Decimal("0.6") if storage_occupancy else Decimal("0.3")
    extra_actions = []
    if values["Sso"]:
        extra_actions.append(("Snow", Decimal("1.2") * values["Sso"]))
    if values["Slp"]:
        extra_actions.append(("Liquid pressure", Decimal("1.2") * values["Slp"]))
    if values["Sep"]:
        extra_actions.append(("Earth pressure", Decimal("1.5") * values["Sep"]))

    combos: list[dict] = []
    def add(name: str, expression: str, result: Decimal) -> None:
        combos.append({"name": name, "expression": expression, "effect": result})

    add("Gravity ULS", "1.2 DL + 1.5 LL", Decimal("1.2")*values["DL"] + Decimal("1.5")*values["LL"])
    for label, action in extra_actions:
        add(f"Gravity + {label}", f"1.2 DL + 0.5 LL + {label}", Decimal("1.2")*values["DL"] + Decimal("0.5")*values["LL"] + action)

    if non_parallel_system:
        for sx in (Decimal("1"), Decimal("-1")):
            for sy in (Decimal("1"), Decimal("-1")):
                exy = sx*values["Ex"] + Decimal("0.3")*sy*values["Ey"]
                eyx = sy*values["Ey"] + Decimal("0.3")*sx*values["Ex"]
                add("Non-parallel seismic X", "DL + λ·LL ± (Ex ± 0.3Ey)", values["DL"]+lam*values["LL"]+exy)
                add("Non-parallel seismic Y", "DL + λ·LL ± (Ey ± 0.3Ex)", values["DL"]+lam*values["LL"]+eyx)
                add("Non-parallel stability X", "0.9 DL ± (Ex ± 0.3Ey)", Decimal("0.9")*values["DL"]+exy)
                add("Non-parallel stability Y", "0.9 DL ± (Ey ± 0.3Ex)", Decimal("0.9")*values["DL"]+eyx)
    else:
        for sign in (Decimal("1"), Decimal("-1")):
            suffix = "+ E" if sign > 0 else "− E"
            add("Seismic " + suffix, "DL + λ·LL ± E", values["DL"]+lam*values["LL"]+sign*values["Ex"])
            add("Stability " + suffix, "0.9 DL ± E", Decimal("0.9")*values["DL"]+sign*values["Ex"])

    if vertical_seismic_z is not None:
        z = _d(vertical_seismic_z, "vertical_seismic_z")
        for sign in (Decimal("1"), Decimal("-1")):
            result = (Decimal("1.1") + Decimal(2)*z/Decimal(3))*values["DL"] + lam*values["LL"] + sign*values["Ex"]
            add("Vertical seismic " + ("+" if sign > 0 else "−"), "(1.1 + 2z/3)DL + λLL ± E", result)

    return {
        "standard": NBC_105_EDITION,
        "concrete_standard": NBC_110_EDITION,
        "engine_version": DESIGN_ENGINE_VERSION,
        "clause": "NBC 105:2025, 3.6.1–3.6.3",
        "lambda": lam,
        "combinations": combos,
        "limitations": [
            "These combinations combine supplied action effects; they do not calculate loads, seismic demand, structural analysis or member capacities.",
            "For non-parallel systems, the supplied Ex and Ey must be signed effects from the structural analysis; review directional sign cases and governing effects.",
            "Member design, serviceability, stability, ductile detailing and project-specific applicability remain separate required checks.",
        ],
    }


DESIGN_WORKFLOWS = {
    "beam": ["section_and_materials", "gravity_and_seismic_actions", "load_combinations", "flexure", "shear", "serviceability", "anchorage_and_detailing", "seismic_beam_checks"],
    "slab": ["panel_geometry_and_supports", "one_way_or_two_way_classification", "loads_and_combinations", "flexure_in_both_directions", "one_way_shear", "punching_shear_if_applicable", "deflection_and_crack_control", "reinforcement_detailing"],
    "column": ["section_and_materials", "axial_and_biaxial_actions", "slenderness", "load_combinations", "P_M_interaction", "shear", "longitudinal_reinforcement", "ties_and_confinement", "strong_column_weak_beam", "foundation_joint_checks"],
}