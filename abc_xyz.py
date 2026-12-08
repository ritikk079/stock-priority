"""Clean UCI Online Retail II and classify products by ABC-XYZ.

ABC: share of total sales value (A = top 80%, B = next 15%, C = last 5%).
XYZ: coefficient of variation of monthly units sold (X <= 0.5, Y <= 1.0, Z > 1.0).
Months with no sales count as zero. Only full calendar months are used.
"""
import re
import sys
import pandas as pd

A_CUTOFF, B_CUTOFF = 0.80, 0.95
X_CUTOFF, Y_CUTOFF = 0.5, 1.0
PRODUCT_CODE = re.compile(r"^\d{5}[A-Za-z]{0,2}$")  # 85123A, 22423; not POST, M, DOT, BANK CHARGES


def clean(df):
    """Return (clean_rows, counts_removed). Expects the raw column names."""
    out = df.copy()
    out["StockCode"] = out["StockCode"].astype("string").str.strip().str.upper()
    out["Invoice"] = out["Invoice"].astype("string")
    removed = {}

    def drop(mask, name):
        nonlocal out
        removed[name] = int(mask.sum())
        out = out[~mask]

    drop(out["Invoice"].str.upper().str.startswith("C").fillna(False), "cancellations")
    drop(out["StockCode"].isna() | ~out["StockCode"].fillna("").str.match(PRODUCT_CODE), "non_product_codes")
    drop(~(out["Quantity"] > 0) | ~(out["Price"] > 0), "non_positive_qty_or_price")
    out = out.assign(Sales=out["Quantity"] * out["Price"])
    return out, removed


def full_months(df):
    """Keep only complete calendar months (the last month is partial if the data stops mid-month)."""
    d = pd.to_datetime(df["InvoiceDate"])
    month = d.dt.to_period("M")
    last = d.max()
    last_is_full = last.day == last.days_in_month
    keep_to = month.max() if last_is_full else month.max() - 1
    return df.assign(Month=month)[month <= keep_to]


def abc_xyz(df):
    df = full_months(df)
    months = pd.period_range(df["Month"].min(), df["Month"].max(), freq="M")
    units = (df.groupby(["StockCode", "Month"])["Quantity"].sum()
               .unstack(fill_value=0).reindex(columns=months, fill_value=0))
    sales = df.groupby("StockCode")["Sales"].sum()
    desc = df.groupby("StockCode")["Description"].agg(lambda s: s.mode().iat[0] if s.notna().any() else "")

    res = pd.DataFrame({"description": desc, "sales": sales,
                        "total_units": units.sum(axis=1),
                        "months_with_sales": (units > 0).sum(axis=1)})
    res["cv"] = units.std(axis=1, ddof=0) / units.mean(axis=1)
    res = res.sort_values("sales", ascending=False)
    # a product is A if the sales ranked above it are still under 80% of the total
    before = res["sales"].cumsum() - res["sales"]
    share_before = before / res["sales"].sum()
    res["cum_share"] = res["sales"].cumsum() / res["sales"].sum()
    res["abc"] = share_before.map(lambda s: "A" if s < A_CUTOFF else ("B" if s < B_CUTOFF else "C"))
    res["xyz"] = res["cv"].map(lambda c: "X" if c <= X_CUTOFF else ("Y" if c <= Y_CUTOFF else "Z"))
    res["class"] = res["abc"] + res["xyz"]
    return res.reset_index().rename(columns={"StockCode": "stock_code"})


def main(path, out_csv="results/abc_xyz_products.csv"):
    raw = pd.read_excel(path, sheet_name=None)  # two sheets: 2009-2010 and 2010-2011
    df = pd.concat(raw.values(), ignore_index=True)
    df = df.rename(columns={"InvoiceNo": "Invoice", "UnitPrice": "Price", "Customer ID": "CustomerID"})
    rows_in = len(df)
    df, removed = clean(df)
    res = abc_xyz(df)
    res.to_csv(out_csv, index=False)
    print(f"rows in {rows_in}, removed {removed}, products {len(res)}")
    print(res["class"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main(sys.argv[1])
