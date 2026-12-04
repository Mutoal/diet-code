"""Price rounding. Two rules that look alike and are not the same: see docs/decisions/0003."""
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal


def round_shelf_price(price: float) -> float:
    """Suggested shelf price: round half up to the cent, then move up to end in 9."""
    cents = int((Decimal(str(price)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    if cents % 10 != 9:
        cents = cents - cents % 10 + 9
    return cents / 100


def round_invoice_amount(amount: float) -> float:
    """Invoice amount: round half even to the cent, as finance requires."""
    cents = int((Decimal(str(amount)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_EVEN))
    return cents / 100
