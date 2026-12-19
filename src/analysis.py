"""Historical KPI analysis of Blinkit, Instamart and Zepto from reported figures.

Every input row in data/quarterly_kpis.csv carries its source URL. Fields that
had to be derived (for example, GOV = orders x AOV) are listed in the
`derived_fields` column, so a reader can tell reported numbers from computed ones.

Metric definitions
------------------
GOV  Gross order value: total value of orders including taxes, fees and discounts.
NOV  Net order value: GOV minus taxes and customer discounts. Eternal reports
     Blinkit on NOV; Swiggy historically reported Instamart on GOV. NOV is used to
     compare the two, because it is the closest to what the customer actually pays.
Adj. EBITDA  Company-defined EBITDA excluding ESOP costs and some one-offs.
Contribution margin  What is left from each order after the variable costs of
     fulfilling it (delivery, packaging, payment, store-level costs, discounts).
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, TABLES = ROOT / "data", ROOT / "outputs" / "tables"
DAYS_PER_QTR = 91.25


def load():
    q = pd.read_csv(DATA / "quarterly_kpis.csv", parse_dates=["quarter_end"])
    za = pd.read_csv(DATA / "zepto_annual.csv")
    zq = pd.read_csv(DATA / "zepto_quarterly.csv")
    return q, za, zq


def kpis(q: pd.DataFrame) -> pd.DataFrame:
    out = []
    for co, g in q.sort_values("quarter_end").groupby("company"):
        g = g.copy()
        g["nov_growth_qoq_pct"] = g["nov_cr"].pct_change() * 100
        g["nov_growth_yoy_pct"] = g["nov_cr"].pct_change(4) * 100
        g["adj_ebitda_pct_nov"] = g["adj_ebitda_cr"] / g["nov_cr"] * 100
        avg_stores = (g["stores_exit"] + g["stores_exit"].shift(1)) / 2
        g["nov_per_store_per_day_lakh"] = g["nov_cr"] * 1e7 / avg_stores / DAYS_PER_QTR / 1e5
        g["adj_ebitda_per_order_inr"] = g["adj_ebitda_cr"] * 1e7 / (g["orders_mn"] * 1e6)
        if co == "Instamart":
            g["adj_ebitda_pct_gov"] = g["adj_ebitda_cr"] / g["gov_cr"] * 100
            g["contribution_cr"] = g["gov_cr"] * g["contribution_margin_pct_gov"] / 100
            g["below_cm_costs_cr"] = g["contribution_cr"] - g["adj_ebitda_cr"]
            g["nov_aov_inr"] = g["aov_inr"] * g["nov_cr"] / g["gov_cr"]
            g["orders_per_store_per_day"] = g["orders_mn"] * 1e6 / avg_stores / DAYS_PER_QTR
        out.append(g)
    return pd.concat(out, ignore_index=True)


def incremental_margin(k: pd.DataFrame, start="Q2FY26", end="Q2FY27") -> pd.DataFrame:
    """Change in adj. EBITDA divided by change in NOV over the last four quarters.

    This is a simple test of operating leverage: of every extra rupee of NOV
    added over the year, how much reached EBITDA?
    """
    rows = []
    for co, g in k.groupby("company"):
        a, b = g.set_index("quarter").loc[start], g.set_index("quarter").loc[end]
        rows.append({"company": co, "nov_added_cr": b.nov_cr - a.nov_cr,
                     "ebitda_change_cr": b.adj_ebitda_cr - a.adj_ebitda_cr,
                     "incremental_margin_pct": (b.adj_ebitda_cr - a.adj_ebitda_cr) / (b.nov_cr - a.nov_cr) * 100,
                     "stores_added": b.stores_exit - a.stores_exit})
    return pd.DataFrame(rows)


def market_share(k: pd.DataFrame) -> pd.DataFrame:
    p = k.pivot(index="quarter", columns="company", values="nov_cr")
    p = p.loc[k[k.company == "Blinkit"]["quarter"]]
    p["blinkit_share_of_two_pct"] = p["Blinkit"] / (p["Blinkit"] + p["Instamart"]) * 100
    return p


def zepto(za: pd.DataFrame, zq: pd.DataFrame) -> pd.DataFrame:
    z = za.copy()
    z["orders_mn_derived"] = z["adj_ebitda_cr"] * 1e7 / z["adj_ebitda_per_order_inr"] / 1e6
    z["revenue_per_order_inr"] = z["operating_revenue_cr"] * 1e7 / (z["orders_mn_derived"] * 1e6)
    z["adj_ebitda_margin_pct_rev"] = z["adj_ebitda_cr"] / z["operating_revenue_cr"] * 100
    return z


def main():
    TABLES.mkdir(parents=True, exist_ok=True)
    q, za, zq = load()
    k = kpis(q)
    inc = incremental_margin(k)
    ms = market_share(k)
    z = zepto(za, zq)
    k.drop(columns=["source", "derived_fields"]).round({c: 2 for c in k.select_dtypes("number").columns}).to_csv(TABLES / "kpis_by_quarter.csv", index=False)
    inc.round(2).to_csv(TABLES / "incremental_margin.csv", index=False)
    ms.round(1).to_csv(TABLES / "nov_market_share.csv")
    z.round(2).to_csv(TABLES / "zepto_unit_economics.csv", index=False)
    return k, inc, ms, z, zq
