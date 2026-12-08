-- One row per product and full calendar month, zero-filled.
with bounds as (
    select min(sale_month) as first_month,
           -- last month counts only if the data reaches its last day
           if(max(sale_date) = last_day(max(sale_date), month),
              max(sale_month), date_sub(max(sale_month), interval 1 month)) as last_month
    from {{ ref('stg_sales_lines') }}
),
months as (
    select m as sale_month
    from bounds, unnest(generate_date_array(first_month, last_month, interval 1 month)) as m
),
products as (select distinct stock_code from {{ ref('stg_sales_lines') }}),
units as (
    select stock_code, sale_month, sum(quantity) as units
    from {{ ref('stg_sales_lines') }}
    group by 1, 2
)
select p.stock_code, m.sale_month, coalesce(u.units, 0) as units
from products p
cross join months m
left join units u using (stock_code, sale_month)
