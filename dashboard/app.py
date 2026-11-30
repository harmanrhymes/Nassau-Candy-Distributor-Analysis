"""Nassau Candy: Product Line Profitability & Margin Performance dashboard.

Run from the project root:  streamlit run dashboard/app.py
"""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="Nassau Candy Profitability", page_icon="📊", layout="wide")

from dashboard.common import sidebar_filters  # noqa: E402
from dashboard.views import (p01_executive, p02_products, p03_divisions, p04_cost,  # noqa: E402
                             p05_concentration, p06_trends, p07_geo, p08_scenarios,
                             p09_recommendations, p10_methodology)

PAGES = [("Executive Overview", p01_executive, "executive", "📈"),
         ("Product Profitability", p02_products, "products", "🍫"),
         ("Division Performance", p03_divisions, "divisions", "🧩"),
         ("Cost & Margin Diagnostics", p04_cost, "cost", "🔍"),
         ("Profit Concentration", p05_concentration, "concentration", "🎯"),
         ("Margin Trends & Sales Mix", p06_trends, "trends", "📉"),
         ("Factory & Regional", p07_geo, "geography", "🏭"),
         ("What-If Simulator", p08_scenarios, "scenarios", "🧪"),
         ("Strategic Recommendations", p09_recommendations, "recommendations", "✅"),
         ("Methodology & Data Quality", p10_methodology, "methodology", "📚")]


def make(module):
    def _page():
        module.render(st.session_state["_ctx"])
    _page.__name__ = module.__name__.split(".")[-1]
    return _page


nav = st.navigation([st.Page(make(m), title=t, url_path=u, icon=i, default=(n == 0))
                     for n, (t, m, u, i) in enumerate(PAGES)])
st.sidebar.markdown("**Nassau Candy Distributor**  \nProduct line profitability · gross margin analysis")
st.session_state["_ctx"] = sidebar_filters()
nav.run()
st.sidebar.caption("Data: validated pipeline output · gross profit = sales − manufacturing cost · "
                   "values in currency units")
