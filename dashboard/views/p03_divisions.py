import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.common import (DIVISION_COLORS, LABELS, download, guard_empty, money, page_header,
                              pct, selection_note, show, style)
from src.metrics import summarize
from src.profitability import division_table


def render(ctx):
    page_header("Division Performance", "Which divisions are financially efficient, and which have structural margin issues?")
    guard_empty(ctx)
    selection_note(ctx)
    dt = division_table(ctx.f)
    cols = st.columns(len(dt))
    for col, r in zip(cols, dt.itertuples()):
        with col.container(border=True):
            st.markdown(f"#### <span style='color:{DIVISION_COLORS.get(r.division)}'>■</span> {r.division}",
                        unsafe_allow_html=True)
            st.metric("Gross margin (weighted)", pct(r.gross_margin_pct))
            st.write(f"Revenue **{money(r.revenue)}** ({pct(r.revenue_contribution_pct, 1)})  \n"
                     f"Gross profit **{money(r.gross_profit)}** ({pct(r.gross_profit_contribution_pct, 1)})  \n"
                     f"GP / unit **{money(r.gross_profit_per_unit)}**  \n"
                     f"Products **{r.products}** · Records **{int(r.records):,}** · Months **{r.active_months}**  \n"
                     f"Evidence strength: **{r.evidence_strength}**")
    st.caption("Sample size matters: a division with few records (e.g. Sugar, 40 rows in the full data) "
               "cannot be judged with the same confidence as Chocolate (9,844 rows). Records are "
               "transactions, not independent products.")

    left, right = st.columns(2)
    with left:
        fig = go.Figure()
        for k, op in [("revenue", 0.45), ("gross_profit", 1.0)]:
            fig.add_bar(x=dt.division, y=dt[k], name=LABELS[k], opacity=op,
                        marker=dict(color=[DIVISION_COLORS.get(x) for x in dt.division], cornerradius=4),
                        hovertemplate="%{x}<br>" + LABELS[k] + " %{y:,.2f}<extra></extra>")
        show(style(fig, title="Revenue (light) vs gross profit (solid)", barmode="group",
                   yaxis=dict(type="log", title="Currency units (log scale)"), legend=False))
    with right:
        fig = go.Figure()
        for k, name in [("revenue_contribution_pct", "Revenue share"), ("gross_profit_contribution_pct", "Gross profit share"),
                        ("cost_contribution_pct", "Cost share")]:
            fig.add_bar(x=dt.division, y=dt[k], name=name, marker_cornerradius=4,
                        marker_color={"revenue_contribution_pct": "#257de0", "gross_profit_contribution_pct": "#00b894",
                                      "cost_contribution_pct": "#f47230"}[k],
                        hovertemplate="%{x}<br>" + name + " %{y:.2f}%<extra></extra>")
        show(style(fig, title="Revenue vs profit vs cost share (imbalance)", barmode="group",
                   yaxis_title="Share of selection (%)"))
        st.caption("Gross-profit share above revenue share means the division earns more than its "
                   "revenue weight (positive contribution gap).")

    left, right = st.columns(2)
    with left:
        pt = summarize(ctx.f, ["division", "product_name"])
        fig = go.Figure()
        for d, g in pt.groupby("division"):
            fig.add_scatter(x=[d] * len(g), y=g.gross_margin_pct, mode="markers", name=d,
                            marker=dict(size=np.sqrt(g.revenue) / 6 + 8, color=DIVISION_COLORS.get(d),
                                        line=dict(width=2, color="white"), opacity=0.85),
                            text=g.product_name, hovertemplate="%{text}<br>Margin %{y:.2f}%<extra></extra>")
        fig.add_scatter(x=dt.division, y=dt.gross_margin_pct, mode="markers", name="Weighted division margin",
                        marker=dict(symbol="line-ew-open", size=40, line=dict(width=3, color="gray")))
        show(style(fig, 400, title="Margin distribution: products by division (size = revenue)",
                   yaxis_title="Gross margin (%)"))
    with right:
        cmp = dt[["division", "gross_margin_pct", "unweighted_mean_product_margin_pct"]]
        fig = go.Figure()
        fig.add_bar(x=cmp.division, y=cmp.gross_margin_pct, name="Weighted (correct KPI)", marker_color="#257de0", marker_cornerradius=4)
        fig.add_bar(x=cmp.division, y=cmp.unweighted_mean_product_margin_pct, name="Unweighted mean of products (comparison only)",
                    marker_color="#9dc8f7", marker_cornerradius=4)
        show(style(fig, 400, title="Average margin: weighted vs unweighted", barmode="group",
                   yaxis_title="Gross margin (%)"))

    m = summarize(ctx.f, ["order_month", "division"])
    metric = st.segmented_control("Monthly trend measure", ["Gross profit", "Revenue", "Gross margin"],
                                  default="Gross profit")
    k = {"Gross profit": "gross_profit", "Revenue": "revenue", "Gross margin": "gross_margin_pct"}[metric or "Gross profit"]
    fig = go.Figure()
    for d, g in m.groupby("division"):
        fig.add_scatter(x=g.order_month, y=g[k], name=d, mode="lines+markers",
                        line=dict(color=DIVISION_COLORS.get(d), width=2), marker=dict(size=8))
    show(style(fig, 360, title=f"Monthly {metric.lower() if metric else 'gross profit'} by division",
               hovermode="x unified", yaxis_title="%" if k == "gross_margin_pct" else "Currency units"))
    if k == "gross_margin_pct":
        st.caption("Division margins move only because product mix within the division changes; "
                   "Other and Sugar swing widely because a handful of transactions changes their mix.")

    st.markdown("#### Product composition within each division")
    comp = summarize(ctx.f, ["division", "product_name"])
    comp["share_of_division_gp_pct"] = 100 * comp.gross_profit / comp.groupby("division").gross_profit.transform("sum")
    st.dataframe(comp[["division", "product_name", "records", "revenue", "gross_profit", "gross_margin_pct",
                       "share_of_division_gp_pct"]].sort_values(["division", "gross_profit"], ascending=[True, False]),
                 hide_index=True, use_container_width=True)
    download(dt, "division_scorecard_filtered")
