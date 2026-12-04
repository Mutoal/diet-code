with sales as (

    select
        s.*,
        p.brand,
        p.category
    from {{ ref('stg_sales') }} s
    join {{ ref('stg_products') }} p using (upc)
    where p.is_active

)

select
    retailer_id,
    week_start,
    brand,
    category,
    sum(cases_shipped * {{ units_per_case('pack_code') }}) as units_shipped,
    sum(units_sold) as units_sold,
    sum(gross_sales) as gross_sales,
    sum(gross_sales - trade_spend - returns_value) as net_revenue,
    sum(units_sold) / nullif(sum(cases_shipped * {{ units_per_case('pack_code') }}), 0) as sell_through_rate
from sales
group by 1, 2, 3, 4
