"""Export the dbt output from BigQuery as two flat CSVs for Tableau Public.

results/tableau_products.csv  one row per product: class, sales, share of sales, sales rank, cv
data/tableau_monthly.csv      one row per product and month with units, plus the product's class (not committed)
Usage: python export_for_tableau.py PROJECT_ID [DATASET] [LOCATION]
"""
import sys
from google.cloud import bigquery


def main(project, dataset="stock_priority", location="EU"):
    client = bigquery.Client(project=project, location=location)
    t = f"`{project}.{dataset}"
    products = client.query(f"""
        select stock_code, description, abc, xyz, concat(abc, xyz) as class, sales,
               safe_divide(sales, sum(sales) over ()) as sales_share,
               row_number() over (order by sales desc, stock_code) as sales_rank,
               cum_share, cv, total_units, months_with_sales
        from {t}.abc_xyz_products`
        order by sales_rank""").to_dataframe(create_bqstorage_client=False)
    products.to_csv("results/tableau_products.csv", index=False)

    monthly = client.query(f"""
        select m.stock_code, p.description, concat(p.abc, p.xyz) as class, p.abc, p.xyz,
               m.sale_month, m.units
        from {t}.product_month_units` m
        join {t}.abc_xyz_products` p using (stock_code)
        order by m.stock_code, m.sale_month""").to_dataframe(create_bqstorage_client=False)
    monthly.to_csv("data/tableau_monthly.csv", index=False)
    print(len(products), "products,", len(monthly), "product-months")


if __name__ == "__main__":
    main(*sys.argv[1:])
