import plotly.graph_objects as go
import streamlit as st

from dashboard.common import download, guard_empty, page_header, pct, selection_note, show, style
from src.concentration import pareto, pareto_summary

MEASURES = {"Revenue": "revenue", "Gross profit": "gross_profit", "Units": "units", "Manufacturing cost": "cost"}
LEVELS = {"Product": "product_name", "Division": "division", "Factory": "factory", "Region": "region",
          "State/Province": "state_province"}


def render(ctx):
    page_header("Profit Concentration", "How dependent is the business on a few products, divisions or factories?")
    guard_empty(ctx)
    selection_note(ctx)
    c1, c2, c3 = st.columns([2, 2, 2])
    measure = c1.segmented_control("Measure", list(MEASURES), default="Gross profit") or "Gross profit"
    level = c2.selectbox("Level", list(LEVELS))
    thr = c3.slider("Pareto threshold (%)", 50, 95, 80, 5) / 100
    by, v = LEVELS[level], MEASURES[measure]
    p = pareto(ctx.f, by, v, thr)
    n = int(p.in_threshold_set.sum())

    fig = go.Figure()
    fig.add_bar(x=p[by], y=p.share_pct, name="Individual share",
                marker=dict(color=["#257de0" if s else "#b6d5f8" for s in p.in_threshold_set], cornerradius=4),
                hovertemplate="%{x}<br>Share %{y:.2f}%<extra></extra>")
    fig.add_scatter(x=p[by], y=p.cumulative_pct, name="Cumulative share", mode="lines+markers",
                    line=dict(color="#f47230", width=2), marker=dict(size=8),
                    hovertemplate="%{x}<br>Cumulative %{y:.2f}%<extra></extra>")
    fig.add_hline(thr * 100, line_dash="dot", line_color="gray", annotation_text=f"{thr:.0%} threshold")
    show(style(fig, 440, title=f"Pareto of {measure.lower()} by {level.lower()} (dark bars = items needed to reach {thr:.0%})",
               yaxis=dict(title="Share of selection (%)", range=[0, 105]), xaxis_tickangle=-35))
    st.caption("Bars and cumulative line share one percentage axis (no dual axis). The item that "
               "crosses the threshold is included in the count.")

    s = pareto_summary(ctx.f, by, thr).set_index("measure").loc[v]
    c = st.columns(5)
    c[0].metric(f"{level}s to reach {thr:.0%}", f"{n} of {len(p)}", pct(100 * n / len(p), 1) + " of items", delta_color="off")
    c[1].metric("Top-1 share", pct(s.top1_share_pct, 1))
    c[2].metric("Top-3 share", pct(s.top3_share_pct, 1))
    c[3].metric("HHI (0–1)", f"{s.hhi:.3f}", f"equal split = {s.equal_share_hhi:.3f}", delta_color="off")
    c[4].metric("Effective number", f"{s.effective_number:.1f}",
                help="1 / HHI: how many equal-sized items would give the same concentration.")
    st.markdown(f"**Is there an 80/20 pattern?** {n} of {len(p)} {level.lower()}s "
                f"({pct(100 * n / len(p), 0)}) account for {pct(s.cumulative_pct_at_cutoff, 1)} of {measure.lower()}. "
                "The pattern is tested, not assumed.")

    st.markdown("#### Dependency across all levels (current measure)")
    rows = []
    for lname, col in LEVELS.items():
        ss = pareto_summary(ctx.f, col, thr).set_index("measure").loc[v]
        rows.append({"Level": lname, "Items": int(ss["items"]), f"Items for {thr:.0%}": int(ss.items_to_reach_threshold),
                     "Top-1 share %": ss.top1_share_pct, "HHI (0–1)": ss.hhi, "HHI points (×10,000)": ss.hhi_points,
                     "Effective number": ss.effective_number})
    import pandas as pd
    t = pd.DataFrame(rows)
    st.dataframe(t, hide_index=True, use_container_width=True, column_config={
        "Top-1 share %": st.column_config.NumberColumn(format="%.2f"), "HHI (0–1)": st.column_config.NumberColumn(format="%.3f"),
        "HHI points (×10,000)": st.column_config.NumberColumn(format="%,.0f"), "Effective number": st.column_config.NumberColumn(format="%.2f")})
    st.caption("HHI is used as a portfolio-dependency measure, not an antitrust test. Geographic "
               "concentration describes where recorded sales occur; it says nothing about congestion, "
               "market size or distribution coverage.")
    download(p, f"pareto_{v}_{by}")
