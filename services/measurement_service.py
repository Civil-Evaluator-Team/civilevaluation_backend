from decimal import Decimal, InvalidOperation, localcontext


FORMULA_VERSION = "1.0"
PI = Decimal("3.1415926535897932384626433833")


def calculate_measurement(calculation_type: str, dimensions: dict[str, Decimal]) -> Decimal:
    values = {key: Decimal(value) for key, value in dimensions.items()}

    def required(*keys: str) -> list[Decimal]:
        missing = [key for key in keys if key not in values]
        if missing:
            raise ValueError(f"Missing dimension(s): {', '.join(missing)}")
        result = [values[key] for key in keys]
        if any(value <= 0 for value in result):
            raise ValueError("Dimensions must be greater than zero")
        return result

    with localcontext() as context:
        context.prec = 24
        if calculation_type == "length":
            distance, = required("length")
            quantity = values.get("quantity", Decimal("1"))
            if quantity <= 0:
                raise ValueError("quantity must be greater than zero")
            result = distance * quantity
        elif calculation_type == "rectangle_area":
            length, width = required("length", "width")
            result = length * width
        elif calculation_type == "triangle_area":
            base, height = required("base", "height")
            result = base * height / Decimal("2")
        elif calculation_type == "circle_area":
            radius, = required("radius")
            result = PI * radius * radius
        elif calculation_type == "trapezoid_area":
            parallel_a, parallel_b, height = required("parallel_a", "parallel_b", "height")
            result = (parallel_a + parallel_b) * height / Decimal("2")
        elif calculation_type == "rectangular_volume":
            length, width, height = required("length", "width", "height")
            result = length * width * height
        elif calculation_type == "rectangle_perimeter":
            length, width = required("length", "width")
            result = Decimal("2") * (length + width)
        elif calculation_type == "circle_circumference":
            radius, = required("radius")
            result = Decimal("2") * PI * radius
        else:
            raise ValueError("Unsupported calculation type")

        return result.quantize(Decimal("0.000001"))