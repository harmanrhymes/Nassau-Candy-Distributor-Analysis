import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.common import download, guard_empty, money, page_header, pct, selection_note, show, style
from src.factory_analysis import factory_table, geography_table
from src.metrics import add_contribution, summarize

US = {"Alabama": "AL", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO", "Connecticut": "CT",
      "Delaware": "DE", "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA", "Idaho": "ID", "Illinois": "IL",
      "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
      "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS", "Missouri": "MO", "Montana": "MT",
      "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
      "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
      "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
      "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
      "Alaska": "AK", "Hawaii": "HI"}


def render(ctx):
    page_header("Factory & Regional Performance", "Which factory-associated portfolios and regions carry the profit?")
    guard_empty(ctx)
    selection_note(ctx)
    st.warning("Factory figures are the **gross profit of products mapped to each factory** in the supplied "
               "reference table — not factory operating profit or efficiency (no overhead, labour, capacity or "
               "shipment-origin data exist). No delivery routes or shipping metrics are shown: ship dates are unreliable.")
    ft = factory_table(ctx.f)
    size_by = st.segmented_control("Marker size", ["Gross profit", "Revenue"], default="Gross profit") or "Gross profit"
    sk = "gross_profit" if size_by == "Gross profit" else "revenue"
    left, right = st.columns([3, 2])
    with left:
      map_tab, xy_tab = st.tabs(["Map", "Coordinate view (works offline)"])
      with xy_tab:
        fig = go.Figure(go.Scatter(x=ft.longitude, y=ft.latitude, mode="markers+text", text=ft.factory,
                                   textposition="top center",
                                   marker=dict(size=np.sqrt(ft[sk].clip(lower=0)) / 6 + 10, color=ft.gross_margin_pct,
                                               colorscale=[[0, "#f47230"], [0.5, "#efefef"], [1, "#257de0"]], cmin=0, cmax=100,
                                               line=dict(width=2, color="white"), colorbar=dict(title="Margin %", thickness=12)),
                                   customdata=np.stack([ft.revenue, ft.gross_profit, ft.gross_margin_pct], axis=1),
                                   hovertemplate="<b>%{text}</b><br>Revenue %{customdata[0]:,.2f}<br>Gross profit "
                                                 "%{customdata[1]:,.2f}<br>Margin %{customdata[2]:.2f}%<extra></extra>"))
        show(style(fig, 460, legend=False, title=f"Factory locations (size = {size_by.lower()}, colour = margin)",
                   xaxis=dict(title="Longitude", range=[-125, -66]),
                   yaxis=dict(title="Latitude", range=[24, 50], scaleanchor="x", scaleratio=1.25)))
      with map_tab:
          st_rev = summarize(ctx.f[ctx.f.country_region == "United States"], "state_province")
          st_rev["code"] = st_rev.state_province.map(US)
          fig = go.Figure(go.Choropleth(locations=st_rev.code, z=st_rev.revenue, locationmode="USA-states",
                                        colorscale=[[0, "#e8f1fc"], [1, "#0e3d7e"]], marker_line_color="white",
                                        colorbar=dict(title="Customer<br>revenue", thickness=12),
                                        text=st_rev.state_province,
                                        hovertemplate="%{text}<br>Customer revenue %{z:,.2f}<extra></extra>"))
          fig.add_scattergeo(lon=ft.longitude, lat=ft.latitude, text=ft.factory, mode="markers+text",
                             textposition="top center", textfont=dict(size=11),
                             marker=dict(size=np.sqrt(ft[sk].clip(lower=0)) / 6 + 10, color=ft.gross_margin_pct,
                                         colorscale=[[0, "#f47230"], [0.5, "#efefef"], [1, "#257de0"]], cmin=0, cmax=100,
                                         line=dict(width=2, color="white"),
                                         colorbar=dict(title="Factory<br>margin %", x=1.12, thickness=12)),
                             customdata=np.stack([ft.revenue, ft.gross_profit, ft.gross_margin_pct], axis=1),
                             hovertemplate="<b>%{text}</b><br>Revenue %{customdata[0]:,.2f}<br>Gross profit %{customdata[1]:,.2f}"
                                           "<br>Margin %{customdata[2]:.2f}%<extra></extra>")
          show(style(fig, 460, legend=False, title=f"Factories (size = {size_by.lower()}, colour = margin) over US customer revenue",
                     geo=dict(scope="north america", projection_type="albers usa", showland=True, landcolor="rgba(200,200,200,0.15)")))
          st.caption("US states only on the map (Canadian sales are in the table below; postal codes are "
                     "3-character prefixes). Factory locations come from the supplied coordinates. "
                       "The map downloads its outlines from cdn.plot.ly; if it appears blank, use the coordinate view.")
    with right:
        g = ft.sort_values("gross_profit")
        fig = go.Figure(go.Bar(x=g.gross_profit, y=g.factory, orientation="h", marker=dict(color="#00b894", cornerradius=4),
                               text=[pct(v, 1) for v in g.gross_profit_contribution_pct], textposition="outside", cliponaxis=False,
                               hovertemplate="%{y}<br>Gross profit %{x:,.2f}<extra></extra>"))
        show(style(fig, 230, legend=False, title="Associated gross profit (label = share)",
                   xaxis=dict(title="Currency units", range=[0, g.gross_profit.max() * 1.2])))
        g = ft.sort_values("gross_margin_pct")
        fig = go.Figure(go.Bar(x=g.gross_margin_pct, y=g.factory, orientation="h", marker=dict(color="#257de0", cornerradius=4),
                               hovertemplate="%{y}<br>Margin %{x:.2f}%<extra></extra>"))
        fig.add_vline(ctx.threshold, line_dash="dot", line_color="gray")
        show(style(fig, 230, legend=False, title="Associated gross margin", xaxis_title="Gross margin (%)"))
    st.dataframe(ft.drop(columns=["latitude", "longitude"]), hide_index=True, use_container_width=True)
    download(ft, "factory_performance_filtered")

    st.markdown("#### Factory product mix")
    fm = add_contribution(summarize(ctx.f, ["factory", "product_name"]))
    fm["share_of_factory_gp_pct"] = 100 * fm.gross_profit / fm.groupby("factory").gross_profit.transform("sum")
    st.dataframe(fm[["factory", "product_name", "revenue", "gross_profit", "gross_margin_pct", "share_of_factory_gp_pct"]]
                 .sort_values(["factory", "gross_profit"], ascending=[True, False]), hide_index=True, use_container_width=True)

    st.markdown("#### Regions, countries and states")
    rt = geography_table(ctx.f, "region")
    left, right = st.columns(2)
    with left:
        fig = go.Figure()
        fig.add_bar(x=rt.region, y=rt.revenue, name="Revenue", marker=dict(color="#257de0", cornerradius=4))
        fig.add_bar(x=rt.region, y=rt.gross_profit, name="Gross profit", marker=dict(color="#00b894", cornerradius=4))
        show(style(fig, 340, title="Revenue and gross profit by region", barmode="group", yaxis_title="Currency units"))
    with right:
        fig = go.Figure(go.Bar(x=rt.region, y=rt.gross_margin_pct, marker=dict(color="#257de0", cornerradius=4),
                               text=[pct(v) for v in rt.gross_margin_pct], textposition="outside"))
        show(style(fig, 340, legend=False, title="Gross margin by region",
                   yaxis=dict(title="Gross margin (%)", range=[min(rt.gross_margin_pct) - 3, max(rt.gross_margin_pct) + 2])))
        st.caption("Axis is zoomed: regional margins differ by well under one point, and the difference "
                   "is entirely product mix (same product prices everywhere).")
    tabs = st.tabs(["Region", "Country", "State / Province"])
    for tab, lvl in zip(tabs, ["region", "country_region", "state_province"]):
        with tab:
            gt = geography_table(ctx.f, lvl)
            st.dataframe(gt, hide_index=True, use_container_width=True)
            download(gt, f"geography_{lvl}")
    st.caption("Low recorded sales in an area are not evidence of weak demand: distribution coverage, market "
               "size and product availability are not in the data.")
