// Shapes of the API responses.

export interface WeeklySales {
  retailer_id: string;
  week_start: string;
  units_sold: number;
  gross: number;
  trade_spend: number;
  net_revenue: number;
  sell_through_rate: number;
}

export interface Product {
  upc: string;
  name: string;
  pack_code: string;
  list_price: number;
  suggested_shelf_price: number;
}
