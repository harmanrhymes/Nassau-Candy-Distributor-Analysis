import pandas as pd
import streamlit as st

from dashboard.common import guard_empty, load_key_figures, money, page_header, pct
from src.concentration import pareto_summary
from src.metrics import summarize
from src.profitability import division_table


def render(ctx):
    page_header("Strategic Recommendations", "What should management protect, improve, develop, review and diversify?")
    guard_empty(ctx)
    st.caption("Recommendations are generated from the current selection's verified figures. They are "
               "proposals for investigation, not validated company strategy.")
    pt, dt = ctx.products(), division_table(ctx.f)
    s = summarize(ctx.f).iloc[0]
    ps = pareto_summary(ctx.f).set_index("measure")
    protect = pt[pt.matrix_segment == "High revenue / high margin"]
    improve = pt[pt.matrix_segment == "High revenue / low margin"].sort_values("margin_gap_value", ascending=False)
    develop = pt[pt.matrix_segment == "Low revenue / high margin"]
    review = pt[pt.recommended_review.str.contains("review", case=False)]
    top_div = dt.iloc[0]

    def card(title, colour, body):
        with st.container(border=True):
            st.markdown(f"#### <span style='color:{colour}'>■</span> {title}", unsafe_allow_html=True)
            st.markdown(body)

    c = st.columns(2)
    with c[0]:
        card("Protect", "#0aac23",
             f"**{len(protect)}** high-revenue, high-margin products deliver "
             f"{pct(protect.gross_profit_contribution_pct.sum(), 1)} of gross profit: "
             + ", ".join(protect.product_name) + ". Safeguard supply, pricing discipline and availability.")
        card("Develop", "#257de0",
             (f"**{len(develop)}** high-margin products with limited recorded sales: " + ", ".join(develop.product_name)
              + ". Test growth cautiously — most have very few records, so demand is unproven.") if len(develop) else
             "No low-revenue / high-margin products in the selection.")
        card("Diversify", "#6a4ce2",
             f"{int(ps.loc['gross_profit', 'items_to_reach_threshold'])} of {len(pt)} products generate ≥80% of gross "
             f"profit; **{top_div.division}** alone contributes {pct(top_div.gross_profit_contribution_pct, 1)}. "
             "Dependence on one product family and two factories is a resilience risk if supply, input costs or demand for that family change.")
    with c[1]:
        card("Improve", "#f2a600",
             (f"**{len(improve)}** high-revenue products sit below the {pct(ctx.threshold, 1)} threshold. Largest "
              f"margin gap value: **{improve.iloc[0].product_name}** ({money(improve.iloc[0].margin_gap_value)}). "
              "Investigate pricing and unit cost; small margin gaps on large revenue add up.") if len(improve) else
             "No high-revenue products below the threshold.")
        card("Review", "#dc3c3d",
             (f"**{len(review)}** products carry a review flag: "
              + "; ".join(f"{r.product_name} ({r.recommended_review.lower()})" for r in review.itertuples())
              + ". Review ≠ discontinue: check fixed costs, cross-selling role, contracts and strategic value first.")
             if len(review) else "No products currently flagged for review.")

    st.markdown("### Recommendation register (whole company, independent of filters)")
    from src.profitability import product_table
    full = product_table(ctx.company).set_index("product_name")
    def gapv(n):
        return full.loc[n, "margin_gap_value"]
    kz = full.loc["Kazookles"]
    kz30 = kz.revenue * 0.30 - kz.gross_profit
    choc = full[full.division == "Chocolate"].gross_profit_contribution_pct.sum()
    reg = [
        ("R1", f"Reprice or re-cost Kazookles ({kz.gross_margin_pct:.2f}% margin)", "Review", "High",
         f"Strong ({int(kz.records)} records, {int(kz.active_months)} months)",
         f"~{gapv('Kazookles'):,.0f} GP at company-margin parity; ~{kz30:,.0f} GP at 30% margin", "Low", "Volume loss if price rises",
         "Pricing / Procurement", "Product margin ≥ 30%"),
        ("R2", "Cost negotiation for Lickable Wallpaper (50% margin, 10.00 unit cost)", "Improve", "High", "Moderate (94 records)",
         f"Up to ~{gapv('Lickable Wallpaper'):,.0f} GP at company-margin parity", "Medium", "Supplier dependency (Secret Factory)", "Procurement", "Unit cost trend"),
        ("R3", "Margin watch on Triple Dazzle Caramel and Milk Chocolate", "Improve", "Medium", "Strong (>2,000 records each)",
         f"~{gapv('Wonka Bar - Triple Dazzle Caramel') + gapv('Wonka Bar - Milk Chocolate'):,.0f} GP combined at company-margin parity", "Low", "Threshold-sensitive (<1 pp below average)", "Commercial finance",
         "Margin vs portfolio average"),
        ("R4", f"Protect core chocolate bars ({choc:.1f}% of gross profit)", "Protect", "High", "Strong", "Defensive (avoid loss)",
         "Medium", "Concentration / input-cost shocks", "Supply chain / Sales", "Share of GP, stock-outs"),
        ("R5", "Growth tests for high-margin sugar lines (Gobstopper, Hair Toffee)", "Develop", "Low", "Weak (3–4 records)",
         "Not defensibly calculable", "Medium", "Unproven demand", "Marketing / Sales", "Test-market sell-through"),
        ("R6", "Portfolio review of Wonka Gum (52%, 0.65 GP/unit)", "Review", "Low", "Moderate (120 records)",
         f"Small ({full.loc['Wonka Gum', 'gross_profit_contribution_pct']:.2f}% of GP)", "Low", "Basket/complementarity role unknown", "Category management", "Contribution per shelf slot"),
        ("R7", "Collect the data needed for net profitability", "Enable", "High", "n/a", "Enables all decisions", "Medium",
         "None", "Finance / IT", "Data available"),
    ]
    st.dataframe(pd.DataFrame(reg, columns=["ID", "Recommendation", "Theme", "Priority", "Evidence strength", "Potential impact",
                                            "Complexity", "Main risk", "Owner", "Success metric"]),
                 hide_index=True, use_container_width=True)
    st.caption("Impact figures come from the full-company pipeline (outputs/tables): margin-gap value = revenue × "
               "shortfall to the benchmark margin. They are upper-bound sizing, assuming unchanged volume.")

    st.markdown("### Additional data required before implementation")
    st.markdown("""
- Operating costs (freight, warehousing, selling, overhead) → net and contribution margin
- Price history, competitor prices and promotions → elasticity and pricing headroom
- Supplier contracts and cost breakdowns → sourcing negotiation targets
- Inventory, capacity and fill-rate data → whether low sales reflect demand or availability
- Reliable order and shipment timestamps, true order and customer keys → basket and customer analysis
- Confirmed currency and division master data (Fizzy Lifting Drinks)
""")
    st.markdown("### Proposed 30-60-90-day plan (proposal, not verified strategy)")
    st.markdown("""
| Window | Actions |
|---|---|
| **30 days** | Validate data issues with the data owner (duplicates, dates, Order ID, currency, division); cost-sheet review for Kazookles and Lickable Wallpaper |
| **60 days** | Pricing test design for Kazookles; supplier negotiation brief; monthly margin-mix dashboard adopted by finance |
| **90 days** | Decide on Kazookles price/cost actions; growth test for high-margin sugar lines; add operating-cost data to move from gross to contribution margin |
""")
