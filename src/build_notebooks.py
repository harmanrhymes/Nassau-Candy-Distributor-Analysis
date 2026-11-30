"""Generate and execute the eight analysis notebooks (they import src/, no duplicated logic).

Usage: python -m src.build_notebooks
"""
import nbformat as nbf
from nbclient import NotebookClient

from src import config

SETUP = """import sys, pathlib
ROOT = pathlib.Path.cwd().parent if pathlib.Path.cwd().name == "notebooks" else pathlib.Path.cwd()
sys.path.insert(0, str(ROOT))
import pandas as pd
from IPython.display import Image
pd.set_option("display.max_columns", 40, "display.width", 200, "display.float_format", "{:,.2f}".format)
from src.data_cleaning import build_validated
df, cleaning_log = build_validated()
print(f"{len(df):,} validated rows")"""

NB = {
 "01_data_validation": ("Data validation", "Can the raw data be trusted? Re-derives every preliminary finding and lists data-quality issues.", [
   ("md", "## 1. Reproduce the brief's preliminary findings"),
   ("code", "from src.data_validation import load_raw, run_checks, compare_to_brief\nraw = load_raw()\nobserved, detail = run_checks(raw)\ncompare_to_brief(observed)"),
   ("md", "## 2. Cleaning log (every rule is logged, even rules that affect 0 rows)"),
   ("code", "cleaning_log"),
   ("md", "## 3. Order ID structure: a customer-product key, not an order"),
   ("md", "Order IDs follow `Country-Year-<CustomerID>-<ProductID>`. Example rows are not shown because the keys contain customer identifiers (D-12)."),
   ("code", "print('Order IDs embedding customer and product:', df.order_id_embeds_customer_product.sum(), 'of', len(df))"),
   ("md", "## 4. Duplicate candidates and their sensitivity"),
   ("code", "from src.metrics import summarize\npd.concat([summarize(df).assign(basis='all'), summarize(df[~df.is_duplicate_candidate]).assign(basis='excl. duplicates')])"),
   ("md", "**Interpretation.** The 313 candidates cannot be proven to be errors, so they are kept and flagged. Removing them changes the margin by only 0.04 pp and changes no product rank."),
 ]),
 "02_exploratory_analysis": ("Exploratory analysis", "Company performance, time trends and geography.", [
   ("code", "from src.metrics import company_kpis, summarize\npd.Series(company_kpis(df))"),
   ("code", "summarize(df, 'order_year')"),
   ("code", "q = summarize(df, 'order_quarter'); q"),
   ("code", "from IPython.display import Image\nImage(str(ROOT/'outputs/charts/fig01_monthly_revenue_gp.png'))"),
   ("code", "summarize(df, 'region').sort_values('revenue', ascending=False)"),
   ("md", "**Interpretation.** Revenue grew about 45% in 2025, with Q4 the strongest quarter in both years. Two years are not enough to prove seasonality. Regional margins differ by under 1 pp."),
 ]),
 "03_product_profitability": ("Product profitability", "Which products drive gross profit, and which are margin risks?", [
   ("code", "from src.profitability import product_table, matrix_sensitivity\npt = product_table(df)\npt[['product_name','division','revenue','gross_profit','gross_margin_pct','gross_profit_per_unit','revenue_rank','gross_profit_rank','gross_margin_rank','margin_risk','matrix_segment','recommended_review']]"),
   ("md", "### Matrix threshold sensitivity: segments are a screening device, not a verdict"),
   ("code", "matrix_sensitivity(df)"),
   ("code", "Image(str(ROOT/'outputs/charts/fig04_profitability_matrix.png'))"),
 ]),
 "04_division_analysis": ("Division analysis", "Division financial efficiency, imbalance and evidence strength.", [
   ("code", "from src.profitability import division_table\ndivision_table(df)"),
   ("md", "### Sensitivity: reference-mapping division for Fizzy Lifting Drinks"),
   ("code", "division_table(df, 'reference_division')[['reference_division','revenue','gross_profit','gross_margin_pct','products','records']]"),
 ]),
 "05_pareto_analysis": ("Pareto and concentration", "Is there an 80/20 pattern? How dependent is the business?", [
   ("code", "from src.concentration import pareto, concentration_all_levels\npareto(df, 'product_name', 'gross_profit')"),
   ("code", "concentration_all_levels(df).drop(columns='items_in_set')"),
   ("code", "Image(str(ROOT/'outputs/charts/fig06_pareto_gross_profit.png'))"),
 ]),
 "06_cost_and_margin_analysis": ("Cost structure, volatility and sales mix", "Unit economics, margin volatility and the mix-vs-rate decomposition.", [
   ("code", "from src.profitability import product_table, unit_economics\nunit_economics(product_table(df))"),
   ("code", "from src.sales_mix import price_cost_constancy, decompose\nprice_cost_constancy(df)[['product_name','rows','price_constant','unit_cost_constant','margin_range_pp']]"),
   ("code", "from src.metrics import margin_volatility\nmargin_volatility(df, 'division')"),
   ("code", "t, s = decompose(df[df.order_year==2024], df[df.order_year==2025])\ns"),
   ("md", "**Interpretation.** Unit economics never change, so the rate effect is zero and the whole margin change is explained by mix."),
 ]),
 "07_factory_analysis": ("Factory and regional analysis", "Gross profit of products associated with each factory, and regional mix effects.", [
   ("code", "from src.factory_analysis import factory_table, region_mix_effect\nfactory_table(df)"),
   ("code", "region_mix_effect(df)"),
   ("md", "These are figures for **associated products**, not factory operating efficiency."),
 ]),
 "08_scenario_analysis": ("Scenario analysis (hypothetical)", "What-if arithmetic on verified baselines. It is not a forecast.", [
   ("code", "from src.profitability import product_table\nfrom src.scenario_analysis import baseline, apply_scenario, scenario_summary, target_margin, gp_preservation_units\nbase = baseline(product_table(df))\npd.Series(scenario_summary(apply_scenario(base, price_change=0.05)))"),
   ("code", "k = base[base.product_name=='Kazookles'].iloc[0]\ntarget_margin(k.price, k.unit_cost, 0.30)"),
   ("code", "gp_preservation_units(k.gross_profit, k.price*1.10, k.unit_cost)"),
   ("md", "No elasticity is estimated, because prices never varied. Volume changes are user assumptions."),
 ]),
}


def build(execute: bool = True):
    out = config.ROOT / "notebooks"
    out.mkdir(exist_ok=True)
    for name, (title, purpose, cells) in NB.items():
        nb = nbf.v4.new_notebook()
        nb.cells = [nbf.v4.new_markdown_cell(f"# {title}\n\n{purpose}\n\nAll KPI logic is imported from `src/`. "
                                             "Run `python -m src.pipeline` first so that figures exist."),
                    nbf.v4.new_code_cell(SETUP)]
        for kind, src in cells:
            nb.cells.append(nbf.v4.new_markdown_cell(src) if kind == "md" else nbf.v4.new_code_cell(src))
        if execute:
            NotebookClient(nb, timeout=180, kernel_name="python3",
                           resources={"metadata": {"path": str(out)}}).execute()
        nbf.write(nb, out / f"{name}.ipynb")
        print("built", name)


if __name__ == "__main__":
    build()
