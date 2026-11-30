"""Shared dashboard plumbing: data loading, global filters, formatting, chart styling.

All KPI arithmetic is delegated to src/ (single source of truth).
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import config  # noqa: E402
from src.metrics import summarize  # noqa: E402
from src.profitability import product_table  # noqa: E402

FACT_PATH = config.PROCESSED_DIR / "dashboard_fact.csv"
KF_PATH = config.OUTPUTS_DIR / "tables" / "key_figures.json"

# Validated categorical slots 1-3 (all-pairs safe) for the three divisions;
# status palette reserved for risk bands and always paired with a text label.
DIVISION_COLORS = {"Chocolate": "#257de0", "Other": "#f47230", "Sugar": "#00b894"}
RISK_COLORS = {"Strong": "#0aac23", "Moderate": "#fbb315", "High risk": "#f18a59",
               "Critical": "#dc3c3d", "n/a": "#9c9c9c"}
RISK_ICON = {"Strong": "●", "Moderate": "▲", "High risk": "◆", "Critical": "■", "n/a": "○"}
SERIES = {"revenue": "#257de0", "gross_profit": "#00b894", "cost": "#f47230", "units": "#6a4ce2"}
LABELS = {"revenue": "Revenue", "gross_profit": "Gross profit", "cost": "Manufacturing cost",
          "units": "Units sold", "gross_margin_pct": "Gross margin (%)"}
CU = "currency units"
HYPOTHETICAL = "HYPOTHETICAL SCENARIO: illustrative arithmetic on verified baselines, not a forecast."


# ------------------------------------------------------------------ data
@st.cache_data(show_spinner="Loading validated data…")
def load_fact() -> pd.DataFrame:
    if not FACT_PATH.exists():
        if config.RAW_PATH.exists():
            from src.pipeline import run
            run()
        else:
            st.error(f"No data found. Place the raw CSV at `{config.RAW_PATH}` and run "
                     "`python -m src.pipeline`, or supply `data/processed/dashboard_fact.csv`.")
            st.stop()
    f = pd.read_csv(FACT_PATH, parse_dates=["order_date", "order_month"])
    f["is_duplicate_candidate"] = f["is_duplicate_candidate"].astype(bool)
    return f


@st.cache_data
def load_key_figures() -> dict:
    return json.loads(KF_PATH.read_text()) if KF_PATH.exists() else {}


@st.cache_data
def load_table(name: str, folder: str = "tables") -> pd.DataFrame:
    p = config.OUTPUTS_DIR / folder / f"{name}.csv"
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


# ------------------------------------------------------------------ filters
@dataclass
class Ctx:
    f: pd.DataFrame                 # filtered selection
    company: pd.DataFrame           # whole company (same dup/classification basis)
    threshold: float                # margin threshold slider (%)
    critical: float
    high: float
    company_margin: float
    filters: dict = field(default_factory=dict)

    @property
    def empty(self) -> bool:
        return self.f.empty or self.f["sales"].sum() <= 0

    def products(self) -> pd.DataFrame:
        return product_table(self.f, self.company, benchmark_pct=self.threshold,
                             critical=self.critical, high=self.high)


DEFAULTS = {"include_dups": True, "classification": "CSV division (primary)",
            "divisions": [], "factories": [], "regions": [], "countries": [], "products": []}


def _reset():
    for k in list(st.session_state):
        if k.startswith("flt_"):
            del st.session_state[k]


def sidebar_filters() -> Ctx:
    fact = load_fact()
    sb = st.sidebar
    sb.markdown("### Filters")
    dmin, dmax = fact["order_date"].min().date(), fact["order_date"].max().date()
    dr = sb.date_input("Order date range", value=(dmin, dmax), min_value=dmin, max_value=dmax,
                       key="flt_dates", help="Based on validated Order Date (Ship Date is quarantined).")
    start, end = (dr if isinstance(dr, (list, tuple)) and len(dr) == 2 else (dmin, dmax))

    classification = sb.radio("Division classification", ["CSV division (primary)",
                              "Reference mapping (sensitivity)"], key="flt_class",
                              help="Fizzy Lifting Drinks is Sugar in the CSV and Other in the "
                                   "supplied mapping (Decision D-03).")
    base = fact.copy()
    if classification.startswith("Reference"):
        base["division"] = base["reference_division"]
    include_dups = sb.toggle("Include 313 duplicate candidates", value=True, key="flt_dups",
                             help="Rows identical except Row ID are retained by default (D-02). "
                                  "Turn off for the sensitivity view.")
    if not include_dups:
        base = base[~base["is_duplicate_candidate"]]

    divisions = sb.multiselect("Division", sorted(base["division"].unique()), key="flt_div",
                               placeholder="All divisions")
    products = sb.multiselect("Product search", sorted(base["product_name"].unique()),
                              key="flt_prod", placeholder="Type to search products")
    with sb.expander("More filters"):
        factories = st.multiselect("Factory", sorted(base["factory"].unique()), key="flt_fac",
                                   placeholder="All factories")
        countries = st.multiselect("Country", sorted(base["country_region"].unique()),
                                   key="flt_cty", placeholder="All countries")
        regions = st.multiselect("Region", sorted(base["region"].unique()), key="flt_reg",
                                 placeholder="All regions")

    company_margin = 100 * base["gross_profit"].sum() / base["sales"].sum()
    threshold = sb.slider("Gross margin threshold (%)", 0.0, 90.0, float(round(company_margin, 1)),
                          0.5, key="flt_thr",
                          help="Benchmark for flags and highlighting. Default = company weighted margin.")
    with sb.expander("Risk band thresholds (illustrative)"):
        critical = st.slider("Critical below (%)", 0.0, 50.0, 15.0, 1.0, key="flt_crit")
        high = st.slider("High risk below (%)", critical, 70.0, max(30.0, critical), 1.0, key="flt_high")
    sb.button("Reset filters", on_click=_reset, use_container_width=True)
    if abs(threshold - round(company_margin, 1)) < 1e-9:
        threshold = company_margin   # slider untouched: use the exact weighted company margin

    f = base[(base["order_date"].dt.date >= start) & (base["order_date"].dt.date <= end)]
    for col, sel in [("division", divisions), ("product_name", products), ("factory", factories),
                     ("country_region", countries), ("region", regions)]:
        if sel:
            f = f[f[col].isin(sel)]
    sb.caption(f"Selection: {int(f['records'].sum()):,} of {int(base['records'].sum()):,} records")
    return Ctx(f=f, company=base, threshold=threshold, critical=critical, high=high,
               company_margin=company_margin,
               filters=dict(start=start, end=end, divisions=divisions, products=products,
                            factories=factories, countries=countries, regions=regions,
                            include_dups=include_dups, classification=classification))


def guard_empty(ctx: Ctx) -> None:
    if ctx.empty:
        st.warning("No records match the current filters. Widen the date range or clear a filter "
                   "(sidebar → **Reset filters**).")
        st.stop()


# ------------------------------------------------------------------ formatting
def money(x: float, decimals: int = 2) -> str:
    return "n/a" if pd.isna(x) else f"{x:,.{decimals}f}"


def pct(x: float, decimals: int = 2) -> str:
    return "n/a" if pd.isna(x) else f"{x:,.{decimals}f}%"


def pp(x: float, decimals: int = 2) -> str:
    return "n/a" if pd.isna(x) else f"{x:+,.{decimals}f} pp"


def risk_label(band: str) -> str:
    return f"{RISK_ICON.get(band, '')} {band}"


def page_header(title: str, question: str):
    st.title(title)
    st.caption(f"**Decision this page supports:** {question}  ·  Monetary values in {CU} "
               "(currency not stated in source).  ·  Gross profit = sales − recorded manufacturing cost.")


def selection_note(ctx: Ctx):
    sel = summarize(ctx.f).iloc[0]
    comp = summarize(ctx.company).iloc[0]
    if abs(sel["revenue"] - comp["revenue"]) > 1e-6:
        st.info(f"Filtered view: the selection holds {pct(100 * sel['revenue'] / comp['revenue'])} of "
                f"company revenue. 'Share' columns use the **selected portfolio** as denominator; "
                f"'of company' columns use the **whole company**.")


def style(fig: go.Figure, height: int = 380, legend: bool = True, **kw) -> go.Figure:
    kw.setdefault("hovermode", "closest")
    if "title" in kw and isinstance(kw["title"], str):
        kw["title"] = dict(text=kw["title"], y=0.985, yanchor="top", x=0.01, xanchor="left",
                           font=dict(size=15))
    fig.update_layout(height=height, margin=dict(l=8, r=8, t=92 if legend else 56, b=8),
                      showlegend=legend, legend=dict(orientation="h", y=1.01, yanchor="bottom",
                                                     x=0, title=None, font=dict(size=12)),
                      font=dict(size=13), bargap=0.25, **kw)
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.18)", zeroline=False)
    return fig


def show(fig: go.Figure):
    st.plotly_chart(fig, use_container_width=True, theme="streamlit",
                    config={"displaylogo": False})


def download(df: pd.DataFrame, name: str, label: str = "Download table (CSV)"):
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), f"{name}.csv", "text/csv",
                       key=f"dl_{name}")
