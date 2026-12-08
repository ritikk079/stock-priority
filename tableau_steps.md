# Tableau Public steps (you do these)

1. Create a Tableau Public account and install Tableau Public Desktop (free).
2. After `python abc_xyz.py <file>` runs, open `results/abc_xyz_products.csv` (or the BigQuery table export of `abc_xyz_products`).
3. Build four sheets:
   - Matrix: rows ABC, columns XYZ, text = count of products, colour = sum of sales.
   - Pareto: stock_code on columns sorted by sales, line of `cum_share`, reference lines at 0.80 and 0.95.
   - Top 20 A-class products: bar of sales, filter abc = A, colour by xyz.
   - Product detail: table of description, sales, cv, class, with a filter on the 9 classes.
4. Combine into one dashboard, add a filter action from the matrix to the detail table.
5. Add a note box: "Ranks priority from sales and demand steadiness. The data has no stock levels, so it cannot show stockouts."
6. Save to Tableau Public, copy the URL into the README. Check you can explain every sheet before listing it anywhere.
