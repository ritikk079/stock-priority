# Tableau Public steps

1. Create a Tableau Public account and install Tableau Public Desktop (free).
2. Open `results/tableau_products.csv` (one row per product, with `sales_share` and `sales_rank`). For a demand-over-time sheet, also open `data/tableau_monthly.csv` (one row per product and month) and relate the two on `stock_code`. Both come from `python export_for_tableau.py PROJECT_ID`.
3. Build four sheets:
   - Matrix: rows ABC, columns XYZ, text = count of products, colour = sum of sales.
   - Pareto: `sales_rank` on columns, line of `cum_share`, reference lines at 0.80 and 0.95.
   - Top 20 A-class products: bar of sales, filter abc = A, colour by xyz.
   - Product detail: table of description, sales, cv, class, with a filter on the 9 classes.
4. Combine into one dashboard, add a filter action from the matrix to Top 20 and the detail table. On the Top 20 sheet, add the action filter to context, so the top 20 is taken inside the clicked class.
5. Add a note box: "Ranks priority from sales and demand steadiness. The data has no stock levels, so it cannot show stockouts."
6. Save to Tableau Public, copy the URL into the README. Check you can explain every sheet before listing it anywhere.
