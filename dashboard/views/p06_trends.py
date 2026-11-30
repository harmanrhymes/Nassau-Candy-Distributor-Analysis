import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.common import (DIVISION_COLORS, LABELS, SERIES, download, guard_empty, page_header,
                              pct, pp, selection_note, show, style)
from src.metrics import margin_volatility, summarize
from src.sales_mix import decompose, monthly_decomposition, monthly_mix

PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]


def render(ctx):
    page_header("Margin Trends & Sales Mix", "Is margin changing because products got less profitable, or because the mix shifted?")
    guard_empty(ctx)
    selection_note(ctx)
    m = summarize(ctx.f, "order_month")
    left, right = st.columns(2)
    with left:
        fig = go.Figure(go.Scatter(x=m.order_month, y=m.gross_margin_pct, mode="lines+markers",
                                   line=dict(color="#257de0", width=2), marker=dict(size=8),
                                   hovertemplate="%{x|%b %Y}<br>Margin %{y:.2f}%<extra></extra>"))
        fig.add_hline(ctx.company_margin, line_dash="dot", line_color="gray", annotation_text="company margin")
        show(style(fig, 360, legend=False, title="Gross margin: monthly weighted margin", yaxis_title="Gross margin (%)"))
    with right:
        fig = go.Figure()
        for k in ["revenue", "gross_profit"]:
            fig.add_scatter(x=m.order_month, y=m[k], name=LABELS[k], mode="lines+markers",
                            line=dict(color=SERIES[k], width=2), marker=dict(size=8))
        show(style(fig, 360, title="Monthly revenue and gross profit", hovermode="x unified", yaxis_title="Currency units"))

    vol = margin_volatility(ctx.f, "product_name")
    vc = margin_volatility(ctx.f)
    c = st.columns(3)
    c[0].metric("Company margin volatility", pp(vc.margin_volatility_pp.iloc[0]).replace("+", ""),
                help="Sample standard deviation of monthly weighted margins (≥ 6 months needed).")
    c[1].metric("Products with zero within-product volatility",
                f"{int((vol.margin_volatility_pp == 0).sum())} of {int(vol.margin_volatility_pp.notna().sum())} measurable")
    c[2].metric("Products with too few months", f"{int(vol.margin_volatility_pp.isna().sum())}")
    st.info("Every product has one fixed selling price and one fixed unit cost across the whole dataset, so "
            "**product-level margin volatility is exactly zero**. The company margin still moves month to "
            "month — that movement is caused entirely by changes in **sales mix**.")

    st.markdown("#### Sales mix over time")
    key = st.segmented_control("Mix by", ["Division", "Product (top 5 + other)"], default="Division") or "Division"
    if key == "Division":
        mm = monthly_mix(ctx.f, "division")
        groups, colors = list(mm.division.unique()), [DIVISION_COLORS.get(d) for d in mm.division.unique()]
        col = "division"
    else:
        top = summarize(ctx.f, "product_name").nlargest(5, "revenue").product_name.tolist()
        f2 = ctx.f.assign(item=ctx.f.product_name.where(ctx.f.product_name.isin(top), "All other products"))
        mm = monthly_mix(f2, "item")
        groups = top + (["All other products"] if (mm["item"] == "All other products").any() else [])
        colors, col = PALETTE[: len(groups)], "item"
    fig = go.Figure()
    for g, colr in zip(groups, colors):
        d = mm[mm[col] == g]
        fig.add_scatter(x=d.order_month, y=d.revenue_share_pct, name=g, stackgroup="one", mode="lines",
                        line=dict(width=0.5, color=colr), hovertemplate=f"{g}<br>%{{x|%b %Y}}: %{{y:.2f}}%<extra></extra>")
    show(style(fig, 380, title="Revenue share by month (stacked to 100%)", hovermode="x unified",
               yaxis=dict(title="Share of monthly revenue (%)", range=[0, 100])))

    st.markdown("#### Mix effect vs rate effect")
    months = sorted(ctx.f.order_month.dt.to_period("M").astype(str).unique())
    years = sorted(ctx.f.order_month.dt.year.unique())
    mode = st.radio("Compare", ["Calendar years", "Two months"], horizontal=True)
    if mode == "Calendar years" and len(years) >= 2:
        a, b = st.columns(2)
        y0 = a.selectbox("Base year", years, index=0)
        y1 = b.selectbox("Comparison year", years, index=len(years) - 1)
        d0, d1 = ctx.f[ctx.f.order_month.dt.year == y0], ctx.f[ctx.f.order_month.dt.year == y1]
        label = f"{y1} vs {y0}"
    elif len(months) >= 2:
        a, b = st.columns(2)
        m0 = a.selectbox("Base month", months, index=len(months) - 2)
        m1 = b.selectbox("Comparison month", months, index=len(months) - 1)
        per = ctx.f.order_month.dt.to_period("M").astype(str)
        d0, d1 = ctx.f[per == m0], ctx.f[per == m1]
        label = f"{m1} vs {m0}"
    else:
        st.caption("Select a date range covering at least two periods.")
        return
    if d0.empty or d1.empty:
        st.warning("One of the selected periods has no sales in the current filters.")
        return
    t, s = decompose(d0, d1)
    c = st.columns(4)
    c[0].metric("Margin (base)", pct(s["margin_0_pct"]))
    c[1].metric("Margin (comparison)", pct(s["margin_1_pct"]), pp(s["actual_change_pp"]))
    c[2].metric("Mix effect", pp(s["mix_effect_pp"]))
    c[3].metric("Rate effect", pp(s["rate_effect_pp"]))
    t = t.sort_values("mix_effect_pp")
    t = t[t.total_effect_pp.abs() > 1e-6]
    fig = go.Figure(go.Waterfall(
        x=["Base margin"] + t.product_name.tolist() + ["Comparison margin"],
        measure=["absolute"] + ["relative"] * len(t) + ["total"],
        y=[s["margin_0_pct"]] + t.total_effect_pp.tolist() + [0],
        increasing=dict(marker_color="#257de0"), decreasing=dict(marker_color="#f47230"),
        totals=dict(marker_color="#9c9c9c"), connector=dict(line=dict(width=1, color="gray")),
        hovertemplate="%{x}<br>%{y:+.4f} pp<extra></extra>"))
    lo = min(s["margin_0_pct"], s["margin_1_pct"]) + min(0, t.total_effect_pp.cumsum().min())
    hi = max(s["margin_0_pct"], s["margin_1_pct"]) + max(0, t.total_effect_pp.cumsum().max())
    show(style(fig, 440, legend=False, title=f"Margin change waterfall by product, {label} (pp)",
               yaxis=dict(title="Gross margin (%)", range=[lo - 0.5, hi + 0.5]), xaxis_tickangle=-35))
    st.caption("Mix = Σ(share change × base margin); Rate = Σ(new share × margin change). The two add up to "
               "the actual change exactly. Entering products are treated as pure mix.")
    tbl = t[["product_name", "share_0", "share_1", "share_change_pp", "margin_0", "margin_1", "mix_effect_pp", "rate_effect_pp"]].round(6)
    st.dataframe(tbl.assign(share_0=100 * tbl.share_0, share_1=100 * tbl.share_1, margin_0=100 * tbl.margin_0,
                            margin_1=100 * tbl.margin_1).rename(columns={"share_0": "Base share %", "share_1": "New share %",
                            "margin_0": "Base margin %", "margin_1": "New margin %"}), hide_index=True, use_container_width=True)
    download(tbl, "mix_rate_decomposition")

    md = monthly_decomposition(ctx.f)
    if not md.empty:
        fig = go.Figure()
        fig.add_bar(x=md.month, y=md.mix_effect_pp, name="Mix effect", marker=dict(color="#257de0", cornerradius=4))
        fig.add_bar(x=md.month, y=md.rate_effect_pp, name="Rate effect", marker=dict(color="#f47230", cornerradius=4))
        show(style(fig, 340, title="Month-over-month margin change: mix vs rate (pp)", barmode="relative",
                   yaxis_title="Percentage points", hovermode="x unified"))
