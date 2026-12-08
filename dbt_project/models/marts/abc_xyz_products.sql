with product_sales as (
    select s.stock_code, sum(s.sales) as sales
    from {{ ref('stg_sales_lines') }} s
    where s.sale_month <= (select max(sale_month) from {{ ref('product_month_units') }})
    group by 1
),
demand as (
    select stock_code,
           sum(units) as total_units,
           countif(units > 0) as months_with_sales,
           safe_divide(stddev_pop(units), avg(units)) as cv
    from {{ ref('product_month_units') }}
    group by 1
),
ranked as (
    select stock_code, sales,
           sum(sales) over (order by sales desc, stock_code rows between unbounded preceding and 1 preceding) as sales_before,
           sum(sales) over () as total_sales,
           sum(sales) over (order by sales desc, stock_code) as sales_running
    from product_sales
),
names as (
    select stock_code, approx_top_count(description, 1)[offset(0)].value as description
    from {{ ref('stg_sales_lines') }}
    where description is not null
    group by 1
)
select
    r.stock_code, n.description, r.sales, d.total_units, d.months_with_sales, d.cv,
    safe_divide(r.sales_running, r.total_sales) as cum_share,
    case when coalesce(r.sales_before, 0) / r.total_sales < {{ var('abc_a_cutoff') }} then 'A'
         when coalesce(r.sales_before, 0) / r.total_sales < {{ var('abc_b_cutoff') }} then 'B'
         else 'C' end as abc,
    case when d.cv <= {{ var('xyz_x_cutoff') }} then 'X'
         when d.cv <= {{ var('xyz_y_cutoff') }} then 'Y'
         else 'Z' end as xyz
from ranked r
join demand d using (stock_code)
left join names n using (stock_code)
