# Stock priority

**[Watch the launch video](https://ritikk079.github.io/assets/video/stock.mp4)**

Which products should a UK online gift retailer count and restock first? This project ranks products by sales value (ABC) and by how steady their monthly demand is (XYZ).

**Result:** of 4,706 products, 110 are high-value with steady demand (AX). They make up 14.7% of sales and are the clearest candidates to count and restock first.

Live dashboards, both built from the CSV exported out of BigQuery:

- HTML: https://ritikk079.github.io/stock-priority/
- Tableau Public: https://public.tableau.com/app/profile/ritik.kumar1567/viz/Stockpriority/Stockpriority

Status: finished. The pandas script has been run on the real data and the results are below. The dbt models on BigQuery give the same results, and both dashboards are live.

## What the data can and cannot answer

The data is UCI Online Retail II (https://archive.ics.uci.edu/dataset/502/online+retail+ii), licensed CC BY 4.0. It holds 1,067,371 invoice lines from 1 December 2009 to 9 December 2011. The UCI page lists eight fields: invoice number, stock code, description, quantity, invoice date, unit price, customer ID and country. None of them is a stock level.

So this project ranks priorities. It cannot show stockouts, overstock or how many days of stock are left. A real restocking decision would also need stock on hand and supplier lead times.

## Method

1. Remove cancellations (invoice numbers starting with C), non-product codes such as POST, M and BANK CHARGES, and lines with zero or negative quantity or price. Product codes are five digits with an optional letter suffix.
2. Use only full calendar months. The last month is dropped if the data stops before its last day, which applies to December 2011.
3. ABC: sort products by sales value (quantity times price). A is the products needed to reach 80% of total sales, B the next 15%, C the last 5%.
4. XYZ: for each product, take units sold per month, counting months with no sales as zero, and compute the coefficient of variation (standard deviation divided by mean). X is up to 0.5, Y up to 1.0, Z above 1.0.

The cutoffs of 80/95 and 0.5/1.0 are common textbook choices, not values fitted to this data. Rows without a customer ID are kept, because the question is about products and these rows still record sales.

## Files

- `abc_xyz.py`: cleaning and classification in pandas. Run `python abc_xyz.py path/to/online_retail_II.xlsx`.
- `tests.py`: 7 tests on a small hand-made table.
- `load_to_bigquery.py`: loads the raw rows into BigQuery. Run `python load_to_bigquery.py data/online_retail_II.xlsx YOUR_PROJECT_ID`.
- `dbt_project/`: the same logic as dbt models for BigQuery, with schema tests. Copy `profiles.example.yml` to `~/.dbt/profiles.yml`, then run `dbt deps` and `dbt build` in that folder.
- `dashboard_template.html`, `build_dashboard.py`: build `index.html`, the interactive dashboard (matrix, Pareto, top 20, product table). Run `python build_dashboard.py` after `export_for_tableau.py`; `index.html` is generated, so change the template and rebuild.
- `export_for_tableau.py`: exports the dbt output as flat CSVs for Tableau (`results/tableau_products.csv` is committed; the monthly file is not).
- `tableau_steps.md`: the steps used for the Tableau Public dashboard.

## Results (pandas, real data)

After cleaning, 30,494 of 1,067,371 rows were removed (19,494 cancellations, 4,884 non-product codes, 6,116 with zero or negative quantity or price). The 24 full months from December 2009 to November 2011 cover 4,706 products and about 19.5 million in sales.

| | X (steady) | Y | Z (erratic) | Total |
|---|---|---|---|---|
| A | 110 | 411 | 510 | 1,031 |
| B | 16 | 243 | 1,000 | 1,259 |
| C | 1 | 155 | 2,260 | 2,416 |

- Only 127 of 4,706 products have steady monthly demand (X). Most products are erratic (Z, 3,770), so demand is very uneven from month to month.
- The 110 AX products are high-value and steady. They make up 14.7% of sales and are the clearest candidates to count and restock first.
- Full per-product output is in `results/abc_xyz_products.csv`.
- This is one run with textbook cutoffs. It ranks products by sales and variability; it does not say how much stock to hold.

## Verification

- `python tests.py` passes (7 tests). They check each cleaning rule, the partial-month rule, the ABC cutoffs and the XYZ calculation on invented rows.
- `python abc_xyz.py data/online_retail_II.xlsx` runs on the full file and the counts above match its output.
- `dbt build` on a BigQuery sandbox project passes all 13 steps (3 models, 10 data tests). Its output has the same 4,706 products, the same nine class counts, and no difference in class, sales or units for any product compared with `results/abc_xyz_products.csv`.

## Rerun

Download `online+retail+ii.zip` from the UCI link above and unzip it into `data/` (the folder is not committed).

## Tableau dashboard

The Tableau dashboard (1200 x 1320) shows the matrix, Pareto curve, top 20 and a product table. On the published page, clicking a matrix cell filters Top 20 and the product table to that class (checked in a browser); the Pareto curve always shows all products. The class filter is a context filter, so Top 20 shows the 20 best sellers inside the clicked class, as the HTML dashboard does. The product table is sorted by sales.

## Credit

Data: Daqing Chen, Online Retail II, UCI Machine Learning Repository, DOI 10.24432/C5CG6D, CC BY 4.0.
