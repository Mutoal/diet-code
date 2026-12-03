# Architecture

## Data flow

Retailers send sales feeds in their own formats. The API parses each feed with that retailer's adapter and loads the rows into the warehouse. dbt builds the marts. The dashboard reads from the API.

## Back end

- `app/metrics.py` holds the business metrics. `compute_sell_through()` is the single definition of sell-through, and `net_revenue()` the single definition of net revenue.
- `app/units.py` is the only place pack sizes are defined.
- `app/dates.py` owns the retail calendar.
- Northmart receives a weekly EDI 852 file from `GET /api/v1/export/edi`.

## Front end

All requests go through `src/api/client.ts`, which adds the base URL and turns error responses into `ApiError`. Components never call `fetch` directly.

## Warehouse

`fct_weekly_sales` is the source for the dashboard. Pack sizes come from the `units_per_case` macro.
