select
    retailer_id,
    cast(week_start as date) as week_start,
    upc,
    pack_code,
    cases_shipped,
    scan_units as units_sold,
    gross_sales,
    trade_spend,
    returns_value
from {{ source('raw', 'sales_lines') }}
