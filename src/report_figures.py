"""Static, numbered figures for the research paper and executive summary.

Every figure is drawn from CSVs in outputs/tables (written by src.pipeline).
Usage: python -m src.report_figures
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import config  # noqa: E402

T = config.OUTPUTS_DIR / "tables"
OUT = config.OUTPUTS_DIR / "charts"
DIV = {"Chocolate": "#257de0", "Other": "#f47230", "Sugar": "#00b894"}
RISK = {"Strong": "#0aac23", "Moderate": "#fbb315", "High risk": "#f18a59", "Critical": "#dc3c3d"}
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlelocation": "left",
                     "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight"})


def short(n: str) -> str:
    return n.replace("Wonka Bar - ", "WB ").replace("Wonka Bar -", "WB ")


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)


def fig_monthly():
    m = pd.read_csv(T / "monthly_performance.csv", parse_dates=["order_month"])
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(m.order_month, m.revenue, color="#257de0", lw=2, marker="o", ms=4, label="Revenue")
    ax.plot(m.order_month, m.gross_profit, color="#00b894", lw=2, marker="o", ms=4, label="Gross profit")
    ax.set_ylabel("Currency units"); ax.legend(loc="upper left", ncol=2)
    ax.set_title("Monthly revenue and gross profit, Jan 2024 – Dec 2025")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    save(fig, "fig01_monthly_revenue_gp")

    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.plot(m.order_month, m.gross_margin_pct, color="#257de0", lw=2, marker="o", ms=4)
    comp = 100 * m.gross_profit.sum() / m.revenue.sum()
    ax.axhline(comp, ls=":", color=MUTED); ax.text(m.order_month.iloc[0], comp + 0.08, f"2-year margin {comp:.2f}%", color=MUTED, fontsize=8)
    ax.set_ylabel("Gross margin (%)"); ax.set_title("Monthly weighted gross margin (axis zoomed: range < 2.3 pp)")
    save(fig, "fig02_monthly_margin")


def fig_products():
    p = pd.read_csv(T / "product_profitability.csv").sort_values("gross_profit")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh([short(n) for n in p.product_name], p.gross_profit, color=[DIV[d] for d in p.division], height=0.7)
    for y, (v, s) in enumerate(zip(p.gross_profit, p.gross_profit_contribution_pct)):
        ax.text(v + 250, y, f"{v:,.0f} ({s:.1f}%)", va="center", fontsize=8, color=TEXT)
    ax.set_xlim(0, p.gross_profit.max() * 1.25); ax.set_xlabel("Gross profit (currency units)")
    ax.grid(axis="y", visible=False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in DIV.values()]
    ax.legend(handles, DIV.keys(), loc="lower right")
    ax.set_title("Gross profit by product (label: value and share of company gross profit)")
    save(fig, "fig03_product_gross_profit")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    bench = 100 * p.gross_profit.sum() / p.revenue.sum()
    med = p.revenue.median()
    for d, g in p.groupby("division"):
        ax.scatter(g.revenue, g.gross_margin_pct, s=np.sqrt(g.gross_profit) * 3 + 20, color=DIV[d],
                   edgecolor="white", lw=1.5, alpha=0.9, label=d, zorder=3)
    for r in p.itertuples():
        if r.division != "Chocolate":
            ax.annotate(short(r.product_name), (r.revenue, r.gross_margin_pct), fontsize=7, color=TEXT,
                        xytext=(4, 4), textcoords="offset points")
    ax.annotate("5 Wonka Bars", (23000, 71.3), xytext=(3000, 80), fontsize=8, arrowprops=dict(arrowstyle="-", color=MUTED))
    ax.set_xscale("log"); ax.axvline(med, ls=":", color=MUTED); ax.axhline(bench, ls=":", color=MUTED)
    ax.text(med * 1.08, 3, f"median revenue {med:,.1f}", fontsize=8, color=MUTED)
    ax.text(11, bench + 1.5, f"weighted margin {bench:.2f}%", fontsize=8, color=MUTED)
    ax.set_xlabel("Product revenue (currency units, log scale)"); ax.set_ylabel("Gross margin (%)")
    ax.set_ylim(0, 90); ax.legend(loc="lower left", markerscale=0.5)
    ax.set_title("Profitability matrix: revenue × gross margin (bubble area ∝ gross profit)")
    save(fig, "fig04_profitability_matrix")


def fig_divisions():
    d = pd.read_csv(T / "division_performance.csv")
    x = np.arange(len(d)); w = 0.26
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for i, (k, lab, col) in enumerate([("revenue_contribution_pct", "Revenue share", "#257de0"),
                                       ("gross_profit_contribution_pct", "Gross profit share", "#00b894"),
                                       ("cost_contribution_pct", "Manufacturing cost share", "#f47230")]):
        ax.bar(x + (i - 1) * w, d[k], w * 0.92, color=col, label=lab)
        for xi, v in zip(x, d[k]):
            ax.text(xi + (i - 1) * w, v + 1.5, f"{v:.1f}", ha="center", fontsize=7)
    ax.set_xticks(x, d.division); ax.set_ylabel("% of company"); ax.set_ylim(0, 110)
    ax.legend(ncol=3, loc="upper right", fontsize=8); ax.grid(axis="x", visible=False)
    ax.set_title("Division shares of revenue, gross profit and manufacturing cost")
    save(fig, "fig05_division_shares")


def fig_pareto():
    p = pd.read_csv(T / "pareto_gross_profit.csv")
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.bar(range(len(p)), p.share_pct, color=["#257de0" if s else "#b6d5f8" for s in p.in_threshold_set])
    ax.plot(range(len(p)), p.cumulative_pct, color="#f47230", marker="o", ms=4, lw=2, label="Cumulative share")
    ax.axhline(80, ls=":", color=MUTED); ax.text(len(p) - 1, 82, "80%", ha="right", color=MUTED, fontsize=8)
    ax.set_xticks(range(len(p)), [short(n) for n in p.product_name], rotation=55, ha="right", fontsize=8)
    ax.set_ylabel("Share of gross profit (%)"); ax.set_ylim(0, 105); ax.legend(loc="center right")
    ax.grid(axis="x", visible=False)
    ax.set_title("Pareto of gross profit by product (dark bars: products needed to reach 80%)")
    save(fig, "fig06_pareto_gross_profit")


def fig_unit_economics():
    u = pd.read_csv(T / "product_profitability.csv")
    fig, ax = plt.subplots(figsize=(6.5, 4.6))
    xs = np.linspace(0, 22, 10)
    for m in (0.25, 0.5, 0.75):
        ax.plot(xs, xs * (1 - m), ls=":", color=MUTED, lw=1)
        xl = min(21.5, 11.6 / (1 - m))          # keep the label inside the plotted area
        ax.text(xl, xl * (1 - m), f"{m:.0%} margin", fontsize=7, color=MUTED, ha="right", va="bottom")
    for d, g in u.groupby("division"):
        ax.scatter(g.avg_selling_price, g.cost_per_unit, color=DIV[d], s=45, edgecolor="white", lw=1.5, label=d, zorder=3)
    for n in ["Kazookles", "Lickable Wallpaper", "Everlasting Gobstopper", "Wonka Gum"]:
        r = u[u.product_name == n].iloc[0]
        ax.annotate(n, (r.avg_selling_price, r.cost_per_unit), xytext=(5, 3), textcoords="offset points", fontsize=7)
    ax.set_xlabel("Selling price per unit"); ax.set_ylabel("Manufacturing cost per unit")
    ax.set_xlim(0, 22); ax.set_ylim(0, 12); ax.legend(loc="upper left")
    ax.set_title("Unit cost vs selling price (dotted: equal-margin lines)")
    save(fig, "fig07_unit_cost_vs_price")


def fig_mix():
    t = pd.read_csv(T / "mix_rate_2025_vs_2024_products.csv").sort_values("mix_effect_pp")
    t = t[t.mix_effect_pp.abs() > 0.001]
    fig, ax = plt.subplots(figsize=(8, 4))
    cols = ["#257de0" if v > 0 else "#f47230" for v in t.mix_effect_pp]
    ax.barh([short(n) for n in t.product_name], t.mix_effect_pp, color=cols, height=0.7)
    for y, v in enumerate(t.mix_effect_pp):
        ax.text(v + (0.02 if v > 0 else -0.02), y, f"{v:+.3f}", va="center", ha="left" if v > 0 else "right", fontsize=7)
    ax.axvline(0, color=MUTED, lw=1); ax.set_xlim(-1.0, 1.35)
    ax.set_xlabel("Contribution to margin change (percentage points)"); ax.grid(axis="y", visible=False)
    ax.set_title("Mix effect by product, 2025 vs 2024 (sum = +0.131 pp; rate effect = 0)")
    save(fig, "fig08_mix_effect")


def fig_factory_region():
    f = pd.read_csv(T / "factory_performance.csv").sort_values("gross_profit")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    axes[0].barh(f.factory, f.gross_profit, color="#00b894", height=0.65)
    for y, (v, s) in enumerate(zip(f.gross_profit, f.gross_profit_contribution_pct)):
        axes[0].text(v + 600, y, f"{s:.1f}%", va="center", fontsize=8)
    axes[0].set_xlim(0, f.gross_profit.max() * 1.25); axes[0].set_xlabel("Associated gross profit")
    axes[0].set_title("Gross profit of associated products"); axes[0].grid(axis="y", visible=False)
    axes[1].barh(f.factory, f.gross_margin_pct, color="#257de0", height=0.65)
    for y, v in enumerate(f.gross_margin_pct):
        axes[1].text(v + 1, y, f"{v:.1f}%", va="center", fontsize=8)
    axes[1].set_xlim(0, 85); axes[1].set_xlabel("Gross margin (%)"); axes[1].set_yticklabels([])
    axes[1].set_title("Associated gross margin"); axes[1].grid(axis="y", visible=False)
    save(fig, "fig09_factory")

    r = pd.read_csv(T / "geography_region.csv")
    fig, ax = plt.subplots(figsize=(6.5, 3))
    ax.bar(r.region, r.revenue_contribution_pct, color="#257de0", width=0.6)
    for x, (v, m) in enumerate(zip(r.revenue_contribution_pct, r.gross_margin_pct)):
        ax.text(x, v + 0.8, f"{v:.1f}% of revenue\nmargin {m:.2f}%", ha="center", fontsize=8)
    ax.set_ylim(0, 42); ax.set_ylabel("Share of revenue (%)"); ax.grid(axis="x", visible=False)
    ax.set_title("Revenue share and gross margin by customer region")
    save(fig, "fig10_regions")


def main():
    fig_monthly(); fig_products(); fig_divisions(); fig_pareto(); fig_unit_economics()
    fig_mix(); fig_factory_region()
    print(sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
