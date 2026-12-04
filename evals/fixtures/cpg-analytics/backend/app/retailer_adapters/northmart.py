"""Northmart sends daily lines: shipments in cases, scan data in units."""
from datetime import date

from app.dates import fiscal_week_start
from app.units import cases_to_units


def parse_feed(payload: dict) -> list[dict]:
    rows = []
    for line in payload.get("lines", []):
        day = date.fromisoformat(line["date"])
        rows.append({
            "retailer_id": "northmart",
            "week_start": fiscal_week_start(day),
            "upc": line["upc"],
            "units_shipped": cases_to_units(line["cases_shipped"], line["pack"]),
            "units_sold": line["scan_units"],
        })
    return rows
