select
    upc,
    product_name,
    brand,
    category
from {{ ref('stg_products') }}
where is_active
