import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.common import (DIVISION_COLORS, RISK_COLORS, download, guard_empty, money,
                              page_header, pct, risk_label, selection_note, show, style)


def _iso(fig, xs, margins, kind):
    for m in margins:
        if kind == "total":   # cost = revenue * (1 - m)
            fig.add_scatter(x=xs, y=xs * (1 - m), mode="lines", line=dict(dash="dot", width=1, color="gray"),
                            name=f"{m:.0%} margin", showlegend=False, hoverinfo="skip")
            fig.add_annotation(x=np.log10(xs[-1]), y=np.log10(xs[-1] * (1 - m)), text=f"{m:.0%}",
                               showarrow=False, font=dict(size=10, color="gray"), xanchor="left")


def render(ctx):
    page_header("Cost & Margin Diagnostics", "Which products are cost-heavy or under-priced, and what should be reviewed?")
    guard_empty(ctx)
    selection_note(ctx)
    pt = ctx.products()
    left, right = st.columns(2)
    with left:
        fig = go.Figure()
        xs = np.geomspace(max(pt.revenue.min() * 0.7, 1), pt.revenue.max() * 1.4, 50)
        _iso(fig, xs, [0.25, 0.5, 0.75], "total")
        for d, g in pt.groupby("division"):
            fig.add_scatter(x=g.revenue, y=g.cost, mode="markers", name=d, text=g.product_name,
                            marker=dict(size=11, color=DIVISION_COLORS.get(d), line=dict(width=2, color="white")),
                            hovertemplate="%{text}<br>Revenue %{x:,.2f}<br>Cost %{y:,.2f}<extra></extra>")
        show(style(fig, 420, title="Manufacturing cost vs revenue (log–log; dotted = equal-margin lines)",
                   xaxis=dict(type="log", title="Revenue (currency units)"),
                   yaxis=dict(type="log", title="Manufacturing cost (currency units)")))
        st.caption("Distance *above* a dotted line = lower margin. Large total cost alone is not "
                   "inefficiency: chocolate bars carry the most cost because they sell the most units.")
    with right:
        fig = go.Figure()
        xs = np.linspace(0, pt.avg_selling_price.max() * 1.1, 20)
        for m in [0.25, 0.5, 0.75]:
            fig.add_scatter(x=xs, y=xs * (1 - m), mode="lines", line=dict(dash="dot", width=1, color="gray"),
                            showlegend=False, hoverinfo="skip")
            fig.add_annotation(x=xs[-1], y=xs[-1] * (1 - m), text=f"{m:.0%} margin", showarrow=False,
                               font=dict(size=10, color="gray"), xanchor="left")
        for d, g in pt.groupby("division"):
            fig.add_scatter(x=g.avg_selling_price, y=g.cost_per_unit, mode="markers", name=d, text=g.product_name,
                            marker=dict(size=11, color=DIVISION_COLORS.get(d), line=dict(width=2, color="white")),
                            hovertemplate="%{text}<br>Price %{x:.2f}<br>Unit cost %{y:.2f}<extra></extra>")
        show(style(fig, 420, title="Unit cost vs selling price per unit",
                   xaxis_title="Selling price per unit", yaxis_title="Manufacturing cost per unit"))

    left, right = st.columns(2)
    with left:
        g = pt.sort_values("gross_profit_per_unit")
        fig = go.Figure(go.Bar(x=g.gross_profit_per_unit, y=g.product_name, orientation="h",
                               marker=dict(color=[DIVISION_COLORS.get(x) for x in g.division], cornerradius=4),
                               hovertemplate="%{y}<br>GP per unit %{x:.2f}<extra></extra>"))
        show(style(fig, 460, legend=False, title="Gross profit per unit", xaxis_title="Currency units per unit"))
    with right:
        g = pt.sort_values("cost_to_revenue_pct")
        fig = go.Figure(go.Bar(x=g.cost_to_revenue_pct, y=g.product_name, orientation="h",
                               marker=dict(color=[RISK_COLORS[b] for b in g.margin_risk], cornerradius=4),
                               customdata=g.margin_risk.map(risk_label),
                               hovertemplate="%{y}<br>Cost / revenue %{x:.2f}%<br>%{customdata}<extra></extra>"))
        fig.add_vline(100 - ctx.threshold, line_dash="dot", line_color="gray",
                      annotation_text=f"threshold {100 - ctx.threshold:.1f}%", annotation_position="bottom right")
        show(style(fig, 460, legend=False, title="Cost-to-revenue ratio (colour = risk band)",
                   xaxis_title="Manufacturing cost as % of revenue"))
        st.caption(f"Bands: ■ Critical < {ctx.critical:.0f}% margin · ◆ High risk < {ctx.high:.0f}% · "
                   f"▲ Moderate < threshold · ● Strong ≥ threshold. Note cost ratio = 100 − margin (identity).")

    st.markdown("### Margin-risk leaderboard and review candidates")
    lb = pt.sort_values("margin_gap_value", ascending=False)[
        ["product_name", "division", "gross_margin_pct", "margin_gap_to_benchmark_pp", "margin_gap_value",
         "revenue", "cost_contribution_pct_of_company", "price_to_cost_ratio", "records", "margin_risk",
         "evidence", "recommended_review"]].copy()
    lb["margin_risk"] = lb.margin_risk.map(risk_label)
    st.dataframe(lb, hide_index=True, use_container_width=True, column_config={
        "gross_margin_pct": st.column_config.NumberColumn("Margin %", format="%.2f"),
        "margin_gap_to_benchmark_pp": st.column_config.NumberColumn("Gap to threshold (pp)", format="%+.2f"),
        "margin_gap_value": st.column_config.NumberColumn("Margin gap value", format="%,.2f",
            help="Revenue × shortfall to threshold: GP that would be added at the threshold margin (hypothetical)."),
        "cost_contribution_pct_of_company": st.column_config.NumberColumn("Cost % of company", format="%.2f"),
        "price_to_cost_ratio": st.column_config.NumberColumn("Price ÷ cost", format="%.2f×")})
    download(lb, "margin_risk_leaderboard")
    st.info("Flags are prompts for investigation. Uncompetitive pricing cannot be claimed without external "
            "price data, and supplier inefficiency cannot be claimed without supplier-level cost data. "
            "Products with fewer than 30 records are marked *insufficient evidence*.")
