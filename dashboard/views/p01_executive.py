import plotly.graph_objects as go
import streamlit as st

from dashboard.common import (DIVISION_COLORS, LABELS, SERIES, guard_empty, money, page_header,
                              pct, pp, selection_note, show, style)
from src.concentration import pareto_summary
from src.metrics import summarize


def render(ctx):
    page_header("Executive Overview", "Where does gross profit come from, and where is it at risk?")
    guard_empty(ctx)
    selection_note(ctx)
    s = summarize(ctx.f).iloc[0]
    c = st.columns(3) + st.columns(3)
    c[0].metric("Total revenue", money(s.revenue))
    c[1].metric("Gross profit", money(s.gross_profit))
    c[2].metric("Manufacturing cost", money(s.cost))
    c[3].metric("Gross margin", pct(s.gross_margin_pct),
                pp(s.gross_margin_pct - ctx.company_margin) + " vs company", delta_color="normal")
    c[4].metric("Gross profit / unit", money(s.gross_profit_per_unit))
    c[5].metric("Units sold", f"{int(s.units):,}")

    m = summarize(ctx.f, "order_month")
    left, right = st.columns([3, 2])
    with left:
        fig = go.Figure()
        for k in ["revenue", "gross_profit"]:
            fig.add_scatter(x=m.order_month, y=m[k], name=LABELS[k], mode="lines+markers",
                            line=dict(color=SERIES[k], width=2), marker=dict(size=8),
                            hovertemplate="%{x|%b %Y}<br>" + LABELS[k] + ": %{y:,.2f}<extra></extra>")
        show(style(fig, title="Monthly revenue and gross profit", hovermode="x unified",
                   yaxis_title="Currency units"))
    with right:
        d = summarize(ctx.f, "division")
        fig = go.Figure()
        for k, op in [("revenue", 0.45), ("gross_profit", 1.0)]:
            fig.add_bar(x=d.division, y=d[k], name=LABELS[k], opacity=op,
                        marker=dict(color=[DIVISION_COLORS.get(x, "#999") for x in d.division],
                                    cornerradius=4),
                        hovertemplate="%{x}<br>" + LABELS[k] + ": %{y:,.2f}<extra></extra>")
        show(style(fig, title="Revenue (light) vs gross profit (solid) by division",
                   barmode="group", yaxis_title="Currency units", legend=False))

    pt = ctx.products()
    left, mid, right = st.columns([2, 1.2, 1.2])
    with left:
        top = pt.nlargest(5, "gross_profit").iloc[::-1]
        fig = go.Figure(go.Bar(x=top.gross_profit, y=top.product_name, orientation="h",
                               marker=dict(color=[DIVISION_COLORS.get(x) for x in top.division], cornerradius=4),
                               text=[pct(v, 1) for v in top.gross_profit_contribution_pct], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}<br>Gross profit: %{x:,.2f}<extra></extra>"))
        show(style(fig, 320, legend=False, title="Top 5 products by gross profit (label = share)",
                   xaxis=dict(title="Gross profit (currency units)", range=[0, top.gross_profit.max() * 1.18])))
    with mid:
        st.markdown("##### Concentration")
        if len(pt) >= 2:
            ps = pareto_summary(ctx.f).set_index("measure")
            st.metric("Products for 80% of gross profit",
                      f"{int(ps.loc['gross_profit', 'items_to_reach_threshold'])} of {len(pt)}")
            st.metric("Top-5 share of gross profit", pct(ps.loc["gross_profit", "top5_share_pct"], 1))
            st.metric("HHI (gross profit, 0–1)", f"{ps.loc['gross_profit', 'hhi']:.3f}",
                      help="Sum of squared shares. Equal split across products = 1/n.")
        else:
            st.caption("Select at least two products for concentration metrics.")
    with right:
        st.markdown("##### Risk indicators")
        risky = pt[pt.margin_risk.isin(["Critical", "High risk"])]
        st.metric("Products below high-risk threshold", f"{len(risky)}",
                  help=f"Margin < {ctx.high:.0f}% (illustrative band).")
        st.metric("Margin gap value", money(pt.margin_gap_value.sum()),
                  help="Extra gross profit if every below-threshold product earned the threshold "
                       "margin on its current revenue. Hypothetical upper bound, not a forecast.")
        top_div = summarize(ctx.f, "division").sort_values("gross_profit").iloc[-1]
        st.metric("Largest division share of GP",
                  pct(100 * top_div.gross_profit / s.gross_profit, 1), top_div.division,
                  delta_color="off")

    st.markdown("#### Verified insights for the current selection")
    lead_rev, lead_gp = pt.loc[pt.revenue.idxmax()], pt.loc[pt.gross_profit.idxmax()]
    worst = pt.loc[pt.gross_margin_pct.idxmin()]
    bullets = [
        f"**{lead_gp.product_name}** generates the most gross profit ({money(lead_gp.gross_profit)}; "
        f"{pct(lead_gp.gross_profit_contribution_pct, 1)} of the selection).",
        (f"The revenue leader is **{lead_rev.product_name}** — "
         + ("also the profit leader." if lead_rev.product_id == lead_gp.product_id else
            f"not the profit leader: its {pct(lead_rev.gross_margin_pct, 1)} margin is below "
            f"{lead_gp.product_name}'s {pct(lead_gp.gross_margin_pct, 1)}.")),
        f"Lowest margin: **{worst.product_name}** at {pct(worst.gross_margin_pct, 1)} "
        f"({worst.margin_risk}).",
        "Every product's unit price and unit cost are constant in the data, so margin movements over "
        "time come entirely from **sales mix** (see *Margin Trends & Sales Mix*).",
    ]
    st.markdown("\n".join(f"- {b}" for b in bullets))
