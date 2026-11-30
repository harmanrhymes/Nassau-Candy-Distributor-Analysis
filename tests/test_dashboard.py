"""Smoke tests: every dashboard page renders without exceptions, including empty filters."""
import pytest

from src import config

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(config.ROOT / "dashboard" / "app.py")
PAGES = ["executive", "products", "divisions", "cost", "concentration", "trends", "geography",
         "scenarios", "recommendations", "methodology"]


@pytest.fixture(autouse=True)
def need_data():
    if not (config.PROCESSED_DIR / "dashboard_fact.csv").exists():
        pytest.skip("run python -m src.pipeline first")


MODULES = ["p01_executive", "p02_products", "p03_divisions", "p04_cost", "p05_concentration",
           "p06_trends", "p07_geo", "p08_scenarios", "p09_recommendations", "p10_methodology"]


def _page_app(module, divisions=None):
    return AppTest.from_string(f"""
import sys; sys.path.insert(0, {str(config.ROOT)!r})
import streamlit as st
from dashboard.common import sidebar_filters
from dashboard.views import {module} as m
if {divisions!r}:
    st.session_state["flt_div"] = {divisions!r}
m.render(sidebar_filters())
""", default_timeout=90)


@pytest.mark.parametrize("module", MODULES)
def test_page_renders_full_data(module):
    at = _page_app(module)
    at.run()
    assert not at.exception, at.exception


@pytest.mark.parametrize("module", MODULES)
def test_page_renders_small_division(module):
    at = _page_app(module, ["Sugar"])
    at.run()
    assert not at.exception, at.exception


def test_app_entrypoint_runs():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert not at.exception, at.exception


def test_kpis_reconcile_with_pipeline():
    import json
    kf = json.loads((config.OUTPUTS_DIR / "tables" / "key_figures.json").read_text())
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    vals = {m.label: m.value for m in at.metric}
    assert vals["Total revenue"] == f"{kf['company']['revenue']:,.2f}"
    assert vals["Gross profit"] == f"{kf['company']['gross_profit']:,.2f}"
    assert vals["Gross margin"] == f"{kf['company']['gross_margin_pct']:,.2f}%"


def test_division_filter_recomputes_weighted_margin():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.sidebar.multiselect(key="flt_div").set_value(["Other"]).run()
    assert not at.exception
    vals = {m.label: m.value for m in at.metric}
    assert vals["Gross margin"] == "44.84%"
    assert vals["Total revenue"] == "9,663.25"


def test_duplicate_toggle():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.sidebar.toggle(key="flt_dups").set_value(False).run()
    vals = {m.label: m.value for m in at.metric}
    assert vals["Total revenue"] == "138,284.12"


def test_empty_selection_does_not_crash():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.sidebar.multiselect(key="flt_div").set_value(["Sugar"]).run()
    at.sidebar.multiselect(key="flt_prod").set_value(["Kazookles"]).run()   # Sugar ∩ Kazookles = empty
    assert not at.exception
    assert any("No records match" in w.value for w in at.warning)
