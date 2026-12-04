"""Valuco sends one record per item per week, keyed by the Friday the week ends."""
from datetime import date

from app.dates import fiscal_week_start


def parse_feed(payload: dict) -> list[dict]:
    rows = []
    for record in payload.get("weekly_items", []):
        week_ending = date.fromisoformat(record["week_ending"])
        rows.append({
            "retailer_id": "valuco",
            "week_start": fiscal_week_start(week_ending, "valuco"),
            "upc": record["gtin"][-12:],
            "units_shipped": record["received_units"],
            "units_sold": record["pos_units"],
        })
    return rows
