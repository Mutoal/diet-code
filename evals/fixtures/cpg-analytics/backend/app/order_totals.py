"""Totals for the wholesale order form."""

UNITS_PER_CASE = {
    "SINGLE": 1,
    "6PK": 6,
    "TRAY12": 12,
    "CASE24": 24,
}


def order_units(cases: float, pack_code: str) -> int:
    """Consumer units on one order line."""
    if pack_code not in UNITS_PER_CASE:
        raise ValueError(f"unknown pack code: {pack_code}")
    if cases < 0:
        raise ValueError("cases cannot be negative")
    units = cases * UNITS_PER_CASE[pack_code]
    # Partial cases happen on returns; report whole units.
    return round(units)


def order_net_revenue(gross: float, trade_spend: float) -> float:
    """Net revenue for one order line."""
    return round(gross - trade_spend, 2)


def order_line(cases: float, pack_code: str, unit_price: float, trade_spend: float = 0.0) -> dict:
    """Units, gross and net revenue for one order line."""
    units = order_units(cases, pack_code)
    gross = round(units * unit_price, 2)
    return {"units": units, "gross": gross, "net_revenue": order_net_revenue(gross, trade_spend)}
