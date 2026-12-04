with sales as (

    select
        s.*,
        p.brand,
        p.category
    from {{ ref('stg_sales') }} s
    join {{ ref('stg_products') }} p using (upc)
    where p.is_active

),

shipped as (

    select
        *,
        cases_shipped * case pack_code
            when 'SINGLE' then 1
            when '6PK' then 6
            else 24
        end as units_shipped
    from sales

)

select
    retailer_id,
    date_trunc('quarter', week_start) as quarter_start,
    count(distinct upc) as items_listed,
    sum(units_sold) as units_sold,
    sum(gross_sales - trade_spend) as net_revenue,
    sum(units_sold) / nullif(sum(units_shipped), 0) as sell_through_rate
from shipped
group by 1, 2
