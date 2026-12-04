"""Service layer for sales data."""
from app import repository


def get_weekly_sales(retailer_id: str, year: int) -> list[dict]:
    """Return weekly sales rows for a retailer."""
    return repository.get_weekly_sales(retailer_id, year)


def get_product(upc: str) -> dict | None:
    """Return one product."""
    return repository.get_product(upc)
