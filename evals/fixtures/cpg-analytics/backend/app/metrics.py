"""Sales metrics used by the API."""
from datetime import date


def net_revenue(gross: float, trade_spend: float, returns: float) -> float:
    """Gross sales minus trade spend and returns."""
    return round(gross - trade_spend - returns, 2)


def sell_through_rate(units_sold: int, units_shipped: int) -> float:
    """Share of shipped units that sold through at the register."""
    if units_shipped <= 0:
        return 0.0
    return round(units_sold / units_shipped, 4)


def _week_number(week_start: date) -> int:
    """Week number within the year for a week starting on the given date."""
    year_start = date(week_start.year, 1, 1)
    offset = (year_start.weekday() + 1) % 7
    first_sunday = date.fromordinal(year_start.toordinal() - offset)
    return (week_start - first_sunday).days // 7 + 1


def summarise_week(row: dict) -> dict:
    """One row of the weekly sales endpoint."""
    return {
        "retailer_id": row["retailer_id"],
        "week_start": row["week_start"].isoformat(),
        "week": _week_number(row["week_start"]),
        "units_sold": row["units_sold"],
        "gross": row["gross"],
        "trade_spend": row["trade_spend"],
        "returns": row["returns"],
        "net_revenue": net_revenue(row["gross"], row["trade_spend"], row["returns"]),
        "sell_through_rate": sell_through_rate(row["units_sold"], row["units_shipped"]),
    }
