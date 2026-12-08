"""Build index.html (the GitHub Pages dashboard) from dashboard_template.html and results/tableau_products.csv."""
import csv
import json

with open("results/tableau_products.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# [code, description, abc, xyz, sales, cv, units, months, rank, cum_share], already sorted by sales rank
data = [[r["stock_code"], r["description"].strip() or r["stock_code"], r["abc"], r["xyz"],
         round(float(r["sales"]), 2), round(float(r["cv"]), 4), int(float(r["total_units"])),
         int(r["months_with_sales"]), int(r["sales_rank"]), round(float(r["cum_share"]), 5)] for r in rows]

with open("dashboard_template.html", encoding="utf-8") as f:
    html = f.read()
html = html.replace("__DATA__", json.dumps(data, separators=(",", ":"), ensure_ascii=False))
with open("index.html", "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
print(f"index.html written with {len(data)} products")
