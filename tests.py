"""Tests on a tiny hand-made table. Not the real data: all values are invented for the test."""
import unittest
import pandas as pd
from abc_xyz import clean, full_months, abc_xyz


def row(inv, code, qty, price, date, desc="X"):
    return dict(Invoice=inv, StockCode=code, Description=desc, Quantity=qty, Price=price, InvoiceDate=date)


class T(unittest.TestCase):
    def test_clean_removes_each_kind(self):
        df = pd.DataFrame([
            row("1", "10001", 1, 1.0, "2010-01-05"),
            row("C2", "10001", -1, 1.0, "2010-01-06"),
            row("3", "POST", 1, 5.0, "2010-01-06"),
            row("4", "BANK CHARGES", 1, 15.0, "2010-01-06"),
            row("5", "10002", 0, 1.0, "2010-01-06"),
            row("6", "10002", 2, 0.0, "2010-01-06"),
            row("7", "85123a", 2, 2.0, "2010-01-06"),
        ])
        out, rem = clean(df)
        self.assertEqual(rem, {"cancellations": 1, "non_product_codes": 2, "non_positive_qty_or_price": 2})
        self.assertEqual(sorted(out["StockCode"]), ["10001", "85123A"])
        self.assertEqual(out.loc[out["StockCode"] == "85123A", "Sales"].iat[0], 4.0)

    def test_partial_last_month_dropped(self):
        df = pd.DataFrame([row("1", "10001", 1, 1, "2010-01-05"), row("2", "10001", 1, 1, "2010-02-09")])
        self.assertEqual(full_months(df)["Month"].astype(str).unique().tolist(), ["2010-01"])

    def test_full_last_month_kept(self):
        df = pd.DataFrame([row("1", "10001", 1, 1, "2010-01-05"), row("2", "10001", 1, 1, "2010-02-28")])
        self.assertEqual(len(full_months(df)), 2)

    def _data(self):
        rows = []
        for m in range(1, 5):  # Jan-Apr, plus a closing 31 Apr-style full month end via May 31
            d = f"2010-0{m}-10"
            rows += [row("a", "10001", 100, 8.0, d, "BIG STEADY"),      # 800 per month, steady
                     row("b", "10002", 10, 1.0, d, "SMALL STEADY")]      # 10 per month
        rows.append(row("k", "10003", 40, 1.0, "2010-02-10", "ONE OFF"))  # one month only
        rows.append(row("z", "10001", 1, 1.0, "2010-04-30"))              # makes April full
        return clean(pd.DataFrame(rows))[0]

    def test_abc_classes(self):
        r = abc_xyz(self._data()).set_index("stock_code")
        self.assertEqual(r.loc["10001", "abc"], "A")
        # 10001 holds 3201 of 3281 (97.6%); the two 40-value products come after the 95% line
        self.assertEqual(r.loc["10002", "abc"], "C")
        self.assertEqual(r.loc["10003", "abc"], "C")
        self.assertEqual(r["cum_share"].iloc[-1].round(6), 1.0)

    def test_xyz_classes(self):
        r = abc_xyz(self._data()).set_index("stock_code")
        self.assertEqual(r.loc["10002", "xyz"], "X")
        self.assertEqual(r.loc["10003", "xyz"], "Z")   # 40 in 1 of 4 months: cv = sqrt(3) > 1
        self.assertAlmostEqual(r.loc["10003", "cv"], 3 ** 0.5)

    def test_zero_months_count(self):
        r = abc_xyz(self._data()).set_index("stock_code")
        self.assertEqual(r.loc["10003", "months_with_sales"], 1)

    def test_a_group_covers_about_80_percent(self):
        r = abc_xyz(self._data())
        a_share = r.loc[r["abc"] == "A", "sales"].sum() / r["sales"].sum()
        self.assertGreaterEqual(a_share, 0.80)


if __name__ == "__main__":
    unittest.main()
