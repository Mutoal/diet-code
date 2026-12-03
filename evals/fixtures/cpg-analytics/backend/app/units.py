"""Pack sizes: how many consumer units are in one shipped case."""

UNITS_PER_CASE = {
    "SINGLE": 1,
    "6PK": 6,
    "TRAY12": 12,
    "CASE24": 24,
}


def cases_to_units(cases: float, pack_code: str) -> int:
    """Convert shipped cases to consumer units."""
    if pack_code not in UNITS_PER_CASE:
        raise ValueError(f"unknown pack code: {pack_code}")
    if cases < 0:
        raise ValueError("cases cannot be negative")
    units = cases * UNITS_PER_CASE[pack_code]
    # Partial cases happen on returns; report whole units.
    return round(units)
