"""Charts (static PNG, light background). Fixed colours: Blinkit = blue, Instamart = orange, Zepto = aqua."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CHARTS = Path(__file__).resolve().parents[1] / "outputs" / "charts"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]
CO = {"Blinkit": SERIES[0], "Instamart": SERIES[1], "Zepto": SERIES[2]}
SC = {"management_case": SERIES[2], "base_case": SERIES[0], "bear_case": SERIES[1]}
SC_LABEL = {"management_case": "Management case", "base_case": "Base case", "bear_case": "Bear case"}
TEXT, TEXT2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
NOTE = "Source: company filings and results coverage; see data/*.csv for row-level sources"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT, "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.titleweight": "bold", "axes.titlesize": 11, "figure.dpi": 150, "savefig.bbox": "tight",
    "axes.axisbelow": True,
})


def _save(fig, name, note=NOTE):
    if note:
        fig.text(0.99, 1.0, note, fontsize=7.5, color=TEXT2, ha="right", va="bottom", style="italic")
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(CHARTS / name, facecolor="white")
    plt.close(fig)


def _end_labels(ax, series: dict, fmt="{}"):
    for name, (x, y) in series.items():
        ax.annotate(fmt.format(name), (x[-1], y[-1]), xytext=(8, 0), textcoords="offset points",
                    va="center", fontweight="bold", color=TEXT, fontsize=9)


def nov_trend(k, ms):
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.4), gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axes[0]
    lab = {}
    for co in ("Blinkit", "Instamart"):
        g = k[k.company == co]
        ax.plot(g["quarter"], g["nov_cr"], color=CO[co], lw=2, marker="o", ms=4)
        lab[co] = (list(g["quarter"]), list(g["nov_cr"]))
    _end_labels(ax, lab)
    ax.set_ylim(0, None)
    ax.set_ylabel("Net order value (₹ crore per quarter)")
    ax.set_title("Net order value per quarter", loc="left")
    ax = axes[1]
    ax.plot(ms.index, ms["blinkit_share_of_two_pct"], color=CO["Blinkit"], lw=2, marker="o", ms=4)
    for x, y in zip(ms.index, ms["blinkit_share_of_two_pct"]):
        ax.text(x, y + 0.6, f"{y:.0f}%", ha="center", fontsize=8, color=TEXT)
    ax.set_ylim(60, 80)
    ax.set_ylabel("Blinkit share of Blinkit + Instamart NOV (%)")
    ax.set_title("Blinkit is pulling away", loc="left")
    for a in axes:
        a.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    _save(fig, "01_nov_trend_and_share.png")


def margin_trend(k):
    fig, ax = plt.subplots(figsize=(10, 4.4))
    lab = {}
    for co in ("Blinkit", "Instamart"):
        g = k[k.company == co]
        ax.plot(g["quarter"], g["adj_ebitda_pct_nov"], color=CO[co], lw=2, marker="o", ms=4)
        lab[co] = (list(g["quarter"]), list(g["adj_ebitda_pct_nov"]))
        last = g.iloc[-1]
        ax.text(last["quarter"], last["adj_ebitda_pct_nov"] + (0.9 if co == "Blinkit" else -1.6),
                f"{last['adj_ebitda_pct_nov']:.1f}%", ha="center", fontsize=8.5)
    _end_labels(ax, lab)
    ax.axhline(0, color=TEXT2, lw=1)
    ax.set_ylabel("Adjusted EBITDA, % of NOV")
    ax.set_title("Adjusted EBITDA margin: Blinkit crossed zero in Q3 FY26; Instamart is still at -13%", loc="left")
    _save(fig, "02_adj_ebitda_margin.png")


def store_productivity(k):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    lab = {}
    for co in ("Blinkit", "Instamart"):
        g = k[(k.company == co) & k["nov_per_store_per_day_lakh"].notna()]
        ax.plot(g["quarter"], g["nov_per_store_per_day_lakh"], color=CO[co], lw=2, marker="o", ms=4)
        lab[co] = (list(g["quarter"]), list(g["nov_per_store_per_day_lakh"]))
    _end_labels(ax, lab)
    ax.set_ylim(0, None)
    ax.set_ylabel("NOV per dark store per day (₹ lakh)")
    ax.set_title("Store productivity: each Blinkit store sells ~40% more per day", loc="left")
    _save(fig, "03_store_productivity.png")


def instamart_bridge(k):
    g = k[k.company == "Instamart"]
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.2))
    ax = axes[0]
    ax.plot(g["quarter"], g["contribution_margin_pct_gov"], color=CO["Instamart"], lw=2, marker="o", ms=4)
    ax.axhline(0, color=TEXT2, lw=1)
    for x, y in zip(g["quarter"], g["contribution_margin_pct_gov"]):
        ax.text(x, y + 0.25, f"{y:.1f}%", ha="center", fontsize=8)
    ax.set_ylabel("% of GOV")
    ax.set_title("Instamart contribution margin: near break-even", loc="left")
    ax = axes[1]
    ax.bar(g["quarter"], g["below_cm_costs_cr"], color="#b8b8b8", width=0.6, edgecolor="white", lw=2)
    for x, y in zip(g["quarter"], g["below_cm_costs_cr"]):
        ax.text(x, y + 10, f"{y:,.0f}", ha="center", fontsize=8)
    ax.set_ylabel("₹ crore per quarter")
    ax.set_title("...but costs below contribution keep rising", loc="left")
    for a in axes:
        a.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    _save(fig, "04_instamart_contribution_vs_overheads.png")


def incremental(inc):
    fig, ax = plt.subplots(figsize=(8, 3))
    y = np.arange(len(inc))
    ax.barh(y, inc["incremental_margin_pct"], color=[CO[c] for c in inc["company"]], height=0.5)
    for i, r in inc.iterrows():
        v = r["incremental_margin_pct"]
        ax.text(max(v, 0) + 0.2, i, f"{v:+.1f}%  (₹{r['ebitda_change_cr']:+,.0f} Cr on ₹{r['nov_added_cr']:,.0f} Cr extra NOV)",
                va="center", ha="left", fontsize=9)
    ax.set_yticks(y, inc["company"])
    ax.axvline(0, color=TEXT2, lw=1)
    ax.set_xlim(-4, 13)
    ax.set_xlabel("Change in adj. EBITDA / change in NOV, Q2 FY26 to Q2 FY27")
    ax.set_title("Incremental margin: how much of each extra rupee of sales reached EBITDA", loc="left")
    _save(fig, "05_incremental_margin.png")


def per_order(k, zq):
    b = k[(k.company == "Blinkit") & k["adj_ebitda_per_order_inr"].notna()].iloc[-1]
    i = k[(k.company == "Instamart") & k["adj_ebitda_per_order_inr"].notna()].iloc[-1]
    z = zq.dropna(subset=["adj_ebitda_per_order_inr"]).iloc[-1]
    rows = [("Blinkit", b["quarter"], b["adj_ebitda_per_order_inr"]),
            ("Instamart", i["quarter"], i["adj_ebitda_per_order_inr"]),
            ("Zepto", z["quarter"], z["adj_ebitda_per_order_inr"])]
    fig, ax = plt.subplots(figsize=(8, 3.2))
    for n, (co, q, v) in enumerate(rows):
        ax.barh(n, v, color=CO[co], height=0.5)
        ax.text(v + (2 if v >= 0 else -2), n, f"₹{v:,.0f}  ({q})", va="center", ha="left" if v >= 0 else "right", fontsize=9)
    ax.set_yticks(range(3), [r[0] for r in rows])
    ax.axvline(0, color=TEXT2, lw=1)
    ax.set_xlim(-95, 30)
    ax.invert_yaxis()
    ax.set_xlabel("Adjusted EBITDA per order (₹), latest quarter available")
    ax.set_title("Profit or loss on every order", loc="left")
    _save(fig, "06_ebitda_per_order.png")


def scenario_paths(paths):
    fig, ax = plt.subplots(figsize=(11, 4.4))
    lab = {}
    for name, df in paths.items():
        ax.plot(df["quarter"], df["adj_ebitda_cr"], color=SC[name], lw=2)
        lab[SC_LABEL[name]] = (list(df["quarter"]), list(df["adj_ebitda_cr"]))
    _end_labels(ax, lab)
    ax.axhline(0, color=TEXT2, lw=1)
    ax.set_ylabel("Instamart adj. EBITDA (₹ crore per quarter)")
    ax.tick_params(axis="x", rotation=45)
    ax.set_title("Instamart path to profitability under three scenarios", loc="left")
    _save(fig, "07_breakeven_scenarios.png", note="Model projection from Q2 FY27 actuals; assumptions in assumptions.yaml")


def mc_charts(sims, cash):
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.2))
    ax = axes[0]
    q = sims["quarters_to_breakeven"]
    counts = q.value_counts().sort_index()
    ax.bar(counts.index, counts.values / len(q) * 100, color=SERIES[1], width=0.8, edgecolor="white", lw=1.5)
    nb = q.isna().mean() * 100
    ax.bar(22, nb, color="#b8b8b8", width=0.8)
    ax.text(22, nb + 1, f"{nb:.0f}%", ha="center", fontsize=9, fontweight="bold")
    ax.set_xticks([4, 8, 12, 16, 20, 22], ["4", "8", "12", "16", "20", "Not in\n5 yrs"])
    ax.set_xlabel("Quarters from Q2 FY27 until adj. EBITDA turns positive")
    ax.set_ylabel("% of simulations")
    ax.set_title("When does Instamart break even?", loc="left")
    ax = axes[1]
    ax.hist(sims["cumulative_losses_until_breakeven_cr"] / 1000, bins=50, color=SERIES[1], edgecolor="white", lw=0.6)
    ax.axvline(cash / 1000, color=TEXT, lw=1.3)
    ax.text(cash / 1000, ax.get_ylim()[1] * 0.95, "  Swiggy cash after\n  Dec 2025 QIP", fontsize=8.5, va="top")
    ax.set_xlabel("Cumulative adj. EBITDA losses until break-even (₹ '000 crore)")
    ax.set_ylabel("Simulations")
    ax.set_title("How much more cash will it need?", loc="left")
    fig.tight_layout()
    _save(fig, "08_monte_carlo_breakeven.png", note="20,000 simulations; assumptions in assumptions.yaml")


def lever_grid(grid: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 4.6))
    vals = grid.to_numpy(dtype=float)
    shown = np.where(np.isnan(vals), 24, vals)
    # sequential single-hue (blue): darker = longer wait
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("seq", ["#e8f1fc", "#257de0", "#0d3b73"])
    im = ax.imshow(shown, cmap=cmap, vmin=1, vmax=24, aspect="auto")
    for (r, c), v in np.ndenumerate(vals):
        txt = "> 20" if np.isnan(v) else f"{int(v)}"
        ax.text(c, r, txt, ha="center", va="center", fontsize=9,
                color="white" if shown[r, c] > 12 else TEXT, fontweight="bold")
    ax.set_xticks(range(grid.shape[1]), [f"{x:.0%}" for x in grid.columns])
    ax.set_yticks(range(grid.shape[0]), [f"{x:.1%}" for x in grid.index])
    ax.set_xlabel("GOV growth per quarter")
    ax.set_ylabel("Growth in below-contribution costs per quarter")
    ax.grid(False)
    ax.set_title("Quarters to break-even: cost discipline matters as much as growth", loc="left")
    _save(fig, "09_breakeven_lever_grid.png", note="CM gain 0.4 pp/quarter, ceiling 4.5% (base case) held constant")
