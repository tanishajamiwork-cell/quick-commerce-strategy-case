"""Runs the quick-commerce case end to end. Usage: python run_all.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

import analysis  # noqa: E402
import breakeven_model as bm  # noqa: E402
import charts  # noqa: E402

TABLES = ROOT / "outputs" / "tables"


def lever_grid(cfg):
    base = cfg["scenarios"]["base_case"]
    growths = [0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10]
    costs = [0.0, 0.01, 0.02, 0.03, 0.035, 0.04, 0.05]
    grid = pd.DataFrame(index=costs, columns=growths, dtype=float)
    for c in costs:
        for g in growths:
            df = bm.project(cfg["start"], {**base, "gov_growth_qoq": g, "below_cm_cost_growth_qoq": c},
                            cfg["horizon_quarters"])
            df.attrs["start_gov"] = cfg["start"]["gov_cr"]
            grid.loc[c, g] = bm.summarise(df)["quarters_to_breakeven"]
    return grid


def main():
    cfg = yaml.safe_load(open(ROOT / "assumptions.yaml"))
    k, inc, ms, z, zq = analysis.main()
    paths, sc = bm.scenarios(cfg)
    sims = bm.monte_carlo(cfg)
    cash = cfg["funding"]["swiggy_cash_after_qip_cr"]
    mcs = bm.mc_summary(sims, cash)
    imp = bm.driver_importance(sims)
    grid = lever_grid(cfg)

    sc.round(2).to_csv(TABLES / "breakeven_scenarios.csv")
    for n, df in paths.items():
        df.round(1).to_csv(TABLES / f"projection_{n}.csv", index=False)
    mcs.round(3).to_csv(TABLES / "monte_carlo_summary.csv", header=["value"])
    imp.round(3).to_csv(TABLES / "driver_importance.csv", header=["rank_correlation_with_losses"])
    grid.to_csv(TABLES / "breakeven_lever_grid.csv")

    charts.nov_trend(k, ms)
    charts.margin_trend(k)
    charts.store_productivity(k)
    charts.instamart_bridge(k)
    charts.incremental(inc)
    charts.per_order(k, zq)
    charts.scenario_paths(paths)
    charts.mc_charts(sims, cash)
    charts.lever_grid(grid)

    latest = k.groupby("company").tail(1).set_index("company")
    print("Latest quarter (Q2 FY27):")
    print(latest[["nov_cr", "adj_ebitda_cr", "adj_ebitda_pct_nov", "stores_exit", "nov_per_store_per_day_lakh"]].round(2))
    print("\nIncremental margin (Q2FY26 -> Q2FY27):\n", inc.round(2).to_string(index=False))
    print("\nScenarios:\n", sc[["breakeven_quarter", "gov_multiple_vs_today", "cumulative_losses_until_breakeven_cr"]].round(2))
    print("\nMonte Carlo:\n", mcs.round(3).to_string())
    print("\nDriver importance:\n", imp.round(2).to_string())
    print("\nLever grid (quarters to break-even):\n", grid)


if __name__ == "__main__":
    main()
