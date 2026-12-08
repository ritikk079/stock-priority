-- Cleaned sales lines: no cancellations, no non-product codes, positive quantity and price.
select
    invoice,
    upper(trim(stock_code)) as stock_code,
    description,
    quantity,
    price,
    quantity * price as sales,
    cast(invoice_date as date) as sale_date,
    date_trunc(cast(invoice_date as date), month) as sale_month
from {{ source('raw', 'online_retail_ii') }}
where not starts_with(upper(invoice), 'C')
  and regexp_contains(upper(trim(stock_code)), r'^[0-9]{5}[A-Z]{0,2}$')
  and quantity > 0
  and price > 0
