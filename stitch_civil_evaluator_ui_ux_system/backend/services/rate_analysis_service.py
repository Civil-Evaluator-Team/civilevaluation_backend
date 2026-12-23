from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext

RATE_FORMULA_VERSION = "1.0"
MONEY_PLACES = Decimal("0.01")


def calculate_unit_rate(resources: list[dict], overhead_percent=0, profit_percent=0, tax_percent=0) -> dict:
    """Calculate a transparent unit rate from user-supplied resource inputs.

    No government rate, wastage, overhead, profit or tax is assumed. All
    percentages and resource rates must be supplied or explicitly defaulted by
    the caller. Tax is applied after direct cost, overhead and profit.
    """
    try:
        overhead = Decimal(str(overhead_percent))
        profit = Decimal(str(profit_percent))
        tax = Decimal(str(tax_percent))
    except (InvalidOperation, TypeError, ValueError) as error:
        raise ValueError("Rate percentages must be valid numbers") from error

    percentages = {"overhead_percent": overhead, "profit_percent": profit, "tax_percent": tax}
    for label, value in percentages.items():
        if not value.is_finite() or value < 0 or value > 100:
            raise ValueError(f"{label} must be between 0 and 100")

    if not resources:
        raise ValueError("Add at least one resource line")

    normalized = []
    with localcontext() as context:
        context.prec = 32
        direct_cost = Decimal("0")
        for index, item in enumerate(resources, start=1):
            try:
                consumption = Decimal(str(item["consumption"]))
                rate = Decimal(str(item["rate"]))
                wastage = Decimal(str(item.get("wastage_percent", 0)))
            except (KeyError, InvalidOperation, TypeError, ValueError) as error:
                raise ValueError(f"Resource line {index} has invalid consumption, rate or wastage") from error
            if not all(value.is_finite() for value in (consumption, rate, wastage)):
                raise ValueError(f"Resource line {index} values must be finite")
            if consumption <= 0:
                raise ValueError(f"Resource line {index} consumption must be greater than zero")
            if rate < 0:
                raise ValueError(f"Resource line {index} rate cannot be negative")
            if wastage < 0 or wastage > 100:
                raise ValueError(f"Resource line {index} wastage must be between 0 and 100")
            effective_consumption = consumption * (Decimal("1") + wastage / Decimal("100"))
            amount = effective_consumption * rate
            rounded_amount = amount.quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
            direct_cost += rounded_amount
            normalized.append({
                **item,
                "consumption": str(consumption),
                "rate": str(rate),
                "wastage_percent": str(wastage),
                "effective_consumption": str(effective_consumption),
                "amount": str(rounded_amount),
            })

        overhead_amount = direct_cost * overhead / Decimal("100")
        cost_with_overhead = direct_cost + overhead_amount
        profit_amount = cost_with_overhead * profit / Decimal("100")
        subtotal = cost_with_overhead + profit_amount
        tax_amount = subtotal * tax / Decimal("100")
        total = subtotal + tax_amount

        def money(value: Decimal) -> Decimal:
            return value.quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)

        return {
            "resources": normalized,
            "direct_cost": money(direct_cost),
            "overhead_percent": overhead,
            "overhead_amount": money(overhead_amount),
            "profit_percent": profit,
            "profit_amount": money(profit_amount),
            "tax_percent": tax,
            "tax_amount": money(tax_amount),
            "total_rate": money(total),
            "formula_version": RATE_FORMULA_VERSION,
        }