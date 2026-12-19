"""Instamart path-to-profitability model.

The logic is a simple two-layer P&L:

    Adj. EBITDA = Contribution margin % x GOV  -  Below-contribution costs

* Contribution margin (CM) is earned per order, so it scales with GOV.
* Below-contribution costs (technology, corporate overheads, brand marketing,
  network costs) are largely fixed in the short run, but have been growing
  about 4-5% a quarter.

Break-even happens when CM% x GOV covers those costs. The model rolls this
forward quarter by quarter and reports:
  * the quarter in which adj. EBITDA turns positive
  * the cumulative losses until then (the cash Swiggy must fund)

It is run for three deterministic scenarios and then as a Monte Carlo
simulation over the four drivers.
"""
import numpy as np
import pandas as pd

QUARTERS = ["Q3FY27", "Q4FY27"] + [f"Q{q}FY{y}" for y in range(28, 33) for q in range(1, 5)]


def project(start: dict, p: dict, horizon: int) -> pd.DataFrame:
    gov, cm, cost = start["gov_cr"], start["contribution_margin_pct"], start["below_cm_costs_cr"]
    rows = []
    for t in range(horizon):
        gov *= 1 + p["gov_growth_qoq"]
        cm = min(cm + p["cm_gain_pp_per_qtr"], p["cm_ceiling_pct"])
        cost *= 1 + p["below_cm_cost_growth_qoq"]
        contrib = gov * cm / 100
        rows.append({"quarter": QUARTERS[t], "gov_cr": gov, "cm_pct": cm, "contribution_cr": contrib,
                     "below_cm_costs_cr": cost, "adj_ebitda_cr": contrib - cost})
    df = pd.DataFrame(rows)
    df["cumulative_adj_ebitda_cr"] = df["adj_ebitda_cr"].cumsum()
    return df


def summarise(df: pd.DataFrame) -> dict:
    pos = df.index[df["adj_ebitda_cr"] > 0]
    be = int(pos[0]) if len(pos) else None
    burn = -df.loc[: be - 1, "adj_ebitda_cr"].clip(upper=0).sum() if be is not None else -df["adj_ebitda_cr"].clip(upper=0).sum()
    return {"breakeven_quarter": df.loc[be, "quarter"] if be is not None else "not within 5 years",
            "quarters_to_breakeven": be + 1 if be is not None else np.nan,
            "gov_at_breakeven_cr": df.loc[be, "gov_cr"] if be is not None else np.nan,
            "gov_multiple_vs_today": df.loc[be, "gov_cr"] / df.attrs["start_gov"] if be is not None else np.nan,
            "cumulative_losses_until_breakeven_cr": burn,
            "adj_ebitda_margin_year5_pct": df["adj_ebitda_cr"].iloc[-4:].sum() / df["gov_cr"].iloc[-4:].sum() * 100}


def scenarios(cfg: dict) -> tuple[dict, pd.DataFrame]:
    paths, rows = {}, []
    for name, p in cfg["scenarios"].items():
        df = project(cfg["start"], p, cfg["horizon_quarters"])
        df.attrs["start_gov"] = cfg["start"]["gov_cr"]
        paths[name] = df
        rows.append({"scenario": name, **p, **summarise(df)})
    return paths, pd.DataFrame(rows).set_index("scenario")


def monte_carlo(cfg: dict) -> pd.DataFrame:
    mc = cfg["monte_carlo"]
    rng = np.random.default_rng(cfg["seed"])
    n = mc["n_simulations"]
    keys = ["gov_growth_qoq", "cm_gain_pp_per_qtr", "cm_ceiling_pct", "below_cm_cost_growth_qoq"]
    draws = {k: rng.triangular(*mc[k], size=n) for k in keys}
    out = []
    for i in range(n):
        p = {k: draws[k][i] for k in keys}
        df = project(cfg["start"], p, cfg["horizon_quarters"])
        df.attrs["start_gov"] = cfg["start"]["gov_cr"]
        s = summarise(df)
        out.append({**p, "quarters_to_breakeven": s["quarters_to_breakeven"],
                    "cumulative_losses_until_breakeven_cr": s["cumulative_losses_until_breakeven_cr"]})
    return pd.DataFrame(out)


def mc_summary(sims: pd.DataFrame, cash: float) -> pd.Series:
    q = sims["quarters_to_breakeven"]
    burn = sims["cumulative_losses_until_breakeven_cr"]
    return pd.Series({
        "prob_breakeven_by_Q4FY28": (q <= 6).mean(),     # 6 quarters after Q2FY27
        "prob_breakeven_by_Q4FY29": (q <= 10).mean(),
        "prob_breakeven_within_5y": q.notna().mean(),
        "median_quarters_to_breakeven": q.median(),
        "median_cumulative_losses_cr": burn.median(),
        "p90_cumulative_losses_cr": burn.quantile(0.9),
        "prob_losses_exceed_cash_buffer": (burn > cash).mean(),
    })


def driver_importance(sims: pd.DataFrame) -> pd.Series:
    """Rank correlation between each driver and cumulative losses (sign shows direction)."""
    cols = ["gov_growth_qoq", "cm_gain_pp_per_qtr", "cm_ceiling_pct", "below_cm_cost_growth_qoq"]
    r = sims[cols + ["cumulative_losses_until_breakeven_cr"]].rank().corr()["cumulative_losses_until_breakeven_cr"]
    return r[cols].sort_values(key=abs, ascending=False)
