select
    upc,
    product_name,
    brand,
    category,
    is_active
from {{ source('raw', 'products') }}
