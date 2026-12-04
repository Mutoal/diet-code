"""API response models."""
from pydantic import BaseModel


class WeeklySalesOut(BaseModel):
    retailer_id: str
    week_start: str
    week: int
    units_sold: int
    gross: float
    trade_spend: float
    returns: float
    net_revenue: float
    sell_through_rate: float


class ProductOut(BaseModel):
    upc: str
    name: str
    pack_code: str
    list_price: float
    suggested_shelf_price: float
