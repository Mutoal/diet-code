"""Data access. Sample data stands in for the warehouse in local development."""
from datetime import date

from app.pricing import round_shelf_price

_WEEKLY_SALES = [
    {"retailer_id": "northmart", "week_start": date(2026, 1, 4), "units_shipped": 1200,
     "units_sold": 950, "gross": 4275.0, "trade_spend": 380.0, "returns": 45.5},
    {"retailer_id": "northmart", "week_start": date(2026, 1, 11), "units_shipped": 1440,
     "units_sold": 1180, "gross": 5310.0, "trade_spend": 610.0, "returns": 0.0},
    {"retailer_id": "valuco", "week_start": date(2026, 1, 3), "units_shipped": 720,
     "units_sold": 655, "gross": 2620.0, "trade_spend": 150.0, "returns": 12.0},
    {"retailer_id": "lakehead", "week_start": date(2026, 1, 4), "units_shipped": 2880,
     "units_sold": 2010, "gross": 7035.0, "trade_spend": 900.0, "returns": 210.0},
]

_PRODUCTS = {
    "036000291452": {"upc": "036000291452", "name": "Sea Salt Oat Crisps 150 g",
                     "pack_code": "CASE24", "list_price": 3.47},
    "4006381333931": {"upc": "4006381333931", "name": "Maple Granola Bites 6 x 30 g",
                      "pack_code": "6PK", "list_price": 4.1},
}


def get_weekly_sales(retailer_id: str, year: int) -> list[dict]:
    return [row for row in _WEEKLY_SALES
            if row["retailer_id"] == retailer_id and row["week_start"].year == year]


def get_product(upc: str) -> dict | None:
    product = _PRODUCTS.get(upc)
    if product is None:
        return None
    return {**product, "suggested_shelf_price": round_shelf_price(product["list_price"] * 1.4)}
