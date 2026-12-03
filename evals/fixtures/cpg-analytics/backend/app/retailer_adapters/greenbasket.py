"""Greenbasket sends sales per store; we report per item across stores."""
from collections import defaultdict
from datetime import date

from app.dates import fiscal_week_start


def parse_feed(payload: dict) -> list[dict]:
    week_start = fiscal_week_start(date.fromisoformat(payload["period_start"]))
    totals = defaultdict(lambda: {"units_shipped": 0, "units_sold": 0})
    for store in payload.get("stores", []):
        for item in store.get("items", []):
            totals[item["upc"]]["units_shipped"] += item["delivered"]
            totals[item["upc"]]["units_sold"] += item["sold"]
    return [{"retailer_id": "greenbasket", "week_start": week_start, "upc": upc, **counts}
            for upc, counts in sorted(totals.items())]
