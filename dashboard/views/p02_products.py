import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.common import (DIVISION_COLORS, RISK_COLORS, download, guard_empty, money,
                              page_header, pct, pp, risk_label, selection_note, show, style)
from src.metrics import summarize

COLS = {"product_name": "Product", "division": "Division", "factory": "Factory",
        "records": "Records", "units": "Units", "revenue": "Revenue", "cost": "Mfg cost",
        "gross_profit": "Gross profit", "gross_margin_pct": "Margin %",
        "gross_profit_per_unit": "GP / unit", "avg_selling_price": "Price / unit",
        "cost_per_unit": "Cost / unit", "revenue_contribution_pct": "Revenue share %",
        "gross_profit_contribution_pct": "GP share %", "contribution_gap_pp": "Gap (pp)",
        "gross_profit_contribution_pct_of_company": "GP % of company",
        "revenue_rank": "Rev rank", "gross_profit_rank": "GP rank", "gross_margin_rank": "Margin rank",
        "gp_per_unit_rank": "GP/unit rank", "margin_risk": "Margin risk",
        "matrix_segment": "Segment", "recommended_review": "Review flag"}


def render(ctx):
    page_header("Product Profitability", "Which products truly drive profit, and which deserve review?")
    guard_empty(ctx)
    selection_note(ctx)
    pt = ctx.products()
    rank_by = st.segmented_control("Leaderboard ranking", ["Gross profit", "Gross margin", "Revenue",
                                   "Units", "GP / unit"], default="Gross profit")
    key = {"Gross profit": "gross_profit", "Gross margin": "gross_margin_pct", "Revenue": "revenue",
           "Units": "units", "GP / unit": "gross_profit_per_unit"}[rank_by or "Gross profit"]
    view = pt.sort_values(key, ascending=False)[list(COLS)].rename(columns=COLS)
    view["Margin risk"] = view["Margin risk"].map(risk_label)
    st.dataframe(view, hide_index=True, use_container_width=True, column_config={
        "Margin %": st.column_config.ProgressColumn(format="%.2f%%", min_value=0, max_value=100),
        "Revenue": st.column_config.NumberColumn(format="%,.2f"),
        "Gross profit": st.column_config.NumberColumn(format="%,.2f"),
        "Mfg cost": st.column_config.NumberColumn(format="%,.2f"),
        "GP / unit": st.column_config.NumberColumn(format="%.2f"),
        "Price / unit": st.column_config.NumberColumn(format="%.2f"),
        "Cost / unit": st.column_config.NumberColumn(format="%.2f"),
        "Revenue share %": st.column_config.NumberColumn(format="%.2f"),
        "GP share %": st.column_config.NumberColumn(format="%.2f"),
        "GP % of company": st.column_config.NumberColumn(format="%.2f"),
        "Gap (pp)": st.column_config.NumberColumn(format="%+.2f")})
    download(pt, "product_profitability_filtered")
    st.caption("Rankings differ because they answer different questions: total gross profit rewards "
               "scale, margin % rewards pricing power, and GP per unit rewards high-value items. "
               f"Flags compare against the margin threshold ({pct(ctx.threshold, 1)}); they mean "
               "*investigate*, never *discontinue*.")

    left, right = st.columns([3, 2])
    with left:
        med = pt.revenue.median()
        fig = go.Figure()
        for d, g in pt.groupby("division"):
            fig.add_scatter(x=g.revenue, y=g.gross_margin_pct, mode="markers+text", name=d,
                            text=g.product_name.where(g.division != "Chocolate", ""),
                            textposition="top center", textfont=dict(size=10),
                            marker=dict(size=np.sqrt(g.gross_profit.clip(lower=0)) / 4 + 9,
                                        color=DIVISION_COLORS.get(d), line=dict(width=2, color="white"),
                                        opacity=0.85),
                            customdata=np.stack([g.product_name, g.units, g.cost, g.gross_profit,
                                                 g.factory], axis=1),
                            hovertemplate="<b>%{customdata[0]}</b><br>Revenue %{x:,.2f}<br>"
                                          "Margin %{y:.2f}%<br>Units %{customdata[1]:,}<br>Cost "
                                          "%{customdata[2]:,.2f}<br>Gross profit %{customdata[3]:,.2f}"
                                          "<br>Factory: %{customdata[4]}<extra></extra>")
        choc = pt[pt.division == "Chocolate"]
        if len(choc):
            fig.add_annotation(x=np.log10(choc.revenue.min()), y=choc.gross_margin_pct.max(), ax=-60, ay=-30,
                               text=f"{len(choc)} Wonka Bars (hover for detail)", font=dict(size=11), arrowcolor="gray")
        fig.add_vline(med, line_dash="dot", line_color="gray",
                      annotation_text=f"median revenue {money(med, 0)}", annotation_position="bottom right")
        fig.add_hline(ctx.threshold, line_dash="dot", line_color="gray",
                      annotation_text=f"threshold {ctx.threshold:.1f}%", annotation_position="bottom left")
        show(style(fig, 470, title="Profitability matrix: revenue (log scale) × gross margin; bubble = gross profit",
                   xaxis=dict(type="log", title="Product revenue (currency units, log scale)"),
                   yaxis_title="Gross margin (%)"))
        st.caption("Quadrants: top-right protect · bottom-right investigate pricing/cost · "
                   "top-left test growth · bottom-left strategic review. Thresholds are analytical "
                   "assumptions; see the sensitivity table on *Methodology*.")
    with right:
        g = pt.sort_values("gross_profit_contribution_pct")
        fig = go.Figure(go.Bar(x=g.gross_profit_contribution_pct, y=g.product_name, orientation="h",
                               marker=dict(color=[DIVISION_COLORS.get(x) for x in g.division], cornerradius=4),
                               hovertemplate="%{y}<br>GP share %{x:.2f}%<extra></extra>"))
        show(style(fig, 470, legend=False, title="Gross profit contribution (% of selection)",
                   xaxis_title="Share of gross profit (%)"))

    st.markdown("### Product deep-dive")
    name = st.selectbox("Select a product", pt.sort_values("gross_profit", ascending=False).product_name)
    r = pt[pt.product_name == name].iloc[0]
    c = st.columns(6)
    c[0].metric("Revenue", money(r.revenue), f"rank {r.revenue_rank}", delta_color="off")
    c[1].metric("Gross profit", money(r.gross_profit), f"rank {r.gross_profit_rank}", delta_color="off")
    c[2].metric("Gross margin", pct(r.gross_margin_pct), pp(r.gross_margin_pct - ctx.threshold) + " vs threshold")
    c[3].metric("GP / unit", money(r.gross_profit_per_unit), f"rank {r.gp_per_unit_rank}", delta_color="off")
    c[4].metric("Revenue share", pct(r.revenue_contribution_pct), f"of company {pct(r.revenue_contribution_pct_of_company)}", delta_color="off")
    c[5].metric("Risk band", risk_label(r.margin_risk))
    left, right = st.columns(2)
    with left:
        fig = go.Figure(go.Waterfall(x=["Selling price", "Manufacturing cost", "Gross profit"],
                                     measure=["absolute", "relative", "total"],
                                     y=[r.avg_selling_price, -r.cost_per_unit, 0],
                                     text=[money(r.avg_selling_price), money(-r.cost_per_unit), money(r.gross_profit_per_unit)],
                                     connector=dict(line=dict(color="gray", width=1)),
                                     increasing=dict(marker_color="#257de0"), decreasing=dict(marker_color="#f47230"),
                                     totals=dict(marker_color="#00b894")))
        show(style(fig, 330, legend=False, title="Unit economics (per unit)", yaxis_title="Currency units per unit"))
    with right:
        m = summarize(ctx.f[ctx.f.product_name == name], "order_month")
        fig = go.Figure(go.Bar(x=m.order_month, y=m.gross_profit, marker=dict(color="#00b894", cornerradius=4),
                               hovertemplate="%{x|%b %Y}<br>Gross profit %{y:,.2f}<extra></extra>"))
        show(style(fig, 330, legend=False, title="Monthly gross profit", yaxis_title="Currency units"))
    st.markdown(f"**Segment:** {r.matrix_segment} → *{r.matrix_action}*  ·  **Review flag:** {r.recommended_review}  "
                f"·  **Evidence:** {r.evidence} ({int(r.records)} records, {int(r.active_months)} active months)")
