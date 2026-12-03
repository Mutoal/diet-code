with weekly as (

    select
        retailer_id,
        week_start,
        upc,
        sum(units_sold) as units_sold,
        sum(trade_spend) as trade_spend
    from {{ ref('stg_sales') }}
    group by 1, 2, 3

),

baseline as (

    select
        retailer_id,
        upc,
        avg(units_sold) as baseline_units
    from weekly
    where trade_spend = 0
    group by 1, 2

)

select
    w.retailer_id,
    w.week_start,
    w.upc,
    w.units_sold,
    b.baseline_units,
    w.units_sold / nullif(b.baseline_units, 0) - 1 as promo_lift
from weekly w
join baseline b using (retailer_id, upc)
where w.trade_spend > 0
