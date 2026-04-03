from decimal import Decimal, ROUND_UP, InvalidOperation


def round_up_2(value: float) -> float:
    try:
        return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_UP))
    except (InvalidOperation, ValueError, TypeError):
        raise
