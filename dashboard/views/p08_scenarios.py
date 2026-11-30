import plotly.graph_objects as go
import streamlit as st

from dashboard.common import HYPOTHETICAL, guard_empty, money, page_header, pct, pp, show, style
from src.scenario_analysis import (apply_scenario, baseline, gp_preservation_units, mix_shift,
                                   scenario_summary, target_margin)


def render(ctx):
    page_header("What-If Scenario Simulator", "What would gross profit look like under different price, cost and volume assumptions?")
    guard_empty(ctx)
    st.error(HYPOTHETICAL + " No price elasticity is estimated (prices never varied in the data), so volume "
             "changes are your assumption, not a prediction.", icon="⚠️")
    pt = ctx.products()
    base = baseline(pt)
    scope = st.radio("Apply changes to", ["All products in selection", "Division", "Factory", "Chosen products"], horizontal=True)
    if scope == "Division":
        sel = st.multiselect("Divisions", sorted(base.division.unique()), default=sorted(base.division.unique())[:1])
        ids = base[base.division.isin(sel)].product_id.tolist()
    elif scope == "Factory":
        sel = st.multiselect("Factories", sorted(base.factory.unique()), default=sorted(base.factory.unique())[:1])
        ids = base[base.factory.isin(sel)].product_id.tolist()
    elif scope == "Chosen products":
        sel = st.multiselect("Products", base.product_name.tolist(), default=base.sort_values("revenue").product_name.tolist()[:1])
        ids = base[base.product_name.isin(sel)].product_id.tolist()
    else:
        ids = base.product_id.tolist()
    if not ids:
        st.warning("Choose at least one item to apply the scenario to.")
        st.stop()

    c = st.columns(3)
    price = c[0].slider("Selling price change (%)", -30.0, 50.0, 0.0, 0.5) / 100
    cost = c[1].slider("Unit manufacturing cost change (%)", -50.0, 30.0, 0.0, 0.5) / 100
    vol = c[2].slider("Sales volume change (%) — your assumption", -50.0, 50.0, 0.0, 0.5) / 100
    s = apply_scenario(base, price, cost, vol, ids)
    r = scenario_summary(s)
    k = st.columns(5)
    k[0].metric("Scenario revenue", money(r["scenario_revenue"]), money(r["revenue_change"]))
    k[1].metric("Scenario gross profit", money(r["scenario_gross_profit"]), money(r["gross_profit_change"]))
    k[2].metric("Scenario gross margin", pct(r["scenario_margin_pct"]), pp(r["margin_change_pp"]))
    k[3].metric("Manufacturing cost savings", money(r["cost_savings"]))
    k[4].metric("Baseline gross profit", money(r["baseline_gross_profit"]))
    fig = go.Figure()
    for lab, col, colr in [("Baseline", "", "#9dc8f7"), ("Scenario", "scn_", "#257de0")]:
        fig.add_bar(x=["Revenue", "Manufacturing cost", "Gross profit"],
                    y=[s[f"{col}revenue"].sum(), s[f"{col}cost"].sum(), s[f"{col}gross_profit"].sum()],
                    name=lab, marker=dict(color=colr, cornerradius=4), hovertemplate="%{x}: %{y:,.2f}<extra>" + lab + "</extra>")
    show(style(fig, 340, title="Baseline vs scenario (hypothetical)", barmode="group", yaxis_title="Currency units"))
    with st.expander("Product-level scenario detail"):
        st.dataframe(s[s.in_scenario][["product_name", "price", "scn_price", "unit_cost", "scn_unit_cost", "units",
                                       "scn_units", "gross_profit", "scn_gross_profit"]], hide_index=True, use_container_width=True)

    st.markdown("### Target margin and gross-profit preservation (single product)")
    name = st.selectbox("Product", base.sort_values("gross_profit", ascending=False).product_name)
    row = base[base.product_name == name].iloc[0]
    c = st.columns(2)
    tgt = c[0].slider("Target gross margin (%)", 0.0, 95.0, float(round(ctx.threshold, 1)), 0.5) / 100
    pc = c[1].slider("Price change for preservation test (%)", -30.0, 50.0, 5.0, 0.5) / 100
    t = target_margin(row.price, row.unit_cost, tgt)
    need = gp_preservation_units(row.gross_profit, row.price * (1 + pc), row.unit_cost)
    k = st.columns(4)
    k[0].metric("Current margin", pct(t["current_margin_pct"]))
    k[1].metric("Required price", money(t["required_price"]), pct(t["required_price_change_pct"]) + " vs now", delta_color="off")
    k[2].metric("Max unit cost at current price", money(t["max_unit_cost"]), pct(t["required_cost_change_pct"]) + " vs now", delta_color="off")
    k[3].metric("Units to keep baseline GP", "n/a (unit GP ≤ 0)" if need != need else f"{need:,.0f}",
                f"{100 * (need / row.units - 1):+.1f}% vs {int(row.units):,} units" if need == need else None, delta_color="off")
    st.caption("Required price = unit cost ÷ (1 − target). Max unit cost = price × (1 − target). Preservation volume = "
               "baseline gross profit ÷ new GP per unit — this keeps **gross** profit, it is not a fixed-cost break-even.")

    st.markdown("### Constrained product-mix shift (illustrative)")
    c = st.columns(2)
    share = c[0].slider("Share of revenue moved away from below-floor products (%)", 0, 100, 20, 5) / 100
    floor = c[1].slider("Margin floor (%)", 0.0, 90.0, float(round(ctx.threshold, 1)), 0.5)
    _, ms = mix_shift(pt, share, floor)
    k = st.columns(3)
    k[0].metric("Gross profit (baseline → scenario)", money(ms["scn_gross_profit"]), money(ms["gross_profit_change"]))
    k[1].metric("Gross margin", pct(ms["scn_margin_pct"]), pp(ms["scn_margin_pct"] - ms["margin_pct"]))
    k[2].metric("Revenue (held constant)", money(ms["scn_revenue"]))
    st.caption("Constraints: revenue moves only to products at/above the floor **within the same division**, pro rata to "
               "their current revenue; total revenue, prices and unit costs are held fixed. Capacity, demand and "
               "substitutability are unknown, so this is a sizing exercise, not an achievable plan.")
