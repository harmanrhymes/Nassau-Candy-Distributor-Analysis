"""Central configuration: paths, schema, tolerances and analytical assumptions.

Every threshold here is an analytical assumption, not Nassau Candy policy.
Changes must be recorded in DECISION_LOG.md.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REFERENCE_DIR = ROOT / "data" / "reference"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUTS_DIR = ROOT / "outputs"
VALIDATION_DIR = OUTPUTS_DIR / "validation"

RAW_FILENAME = "Nassau Candy Distributor.csv"
RAW_PATH = RAW_DIR / RAW_FILENAME

# Original column names, preserved exactly as supplied.
RAW_COLUMNS = [
    "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID",
    "Country/Region", "City", "State/Province", "Postal Code", "Division",
    "Region", "Product ID", "Product Name", "Sales", "Units", "Gross Profit", "Cost",
]

# snake_case names for the analytical dataset only.
COLUMN_RENAME = {c: c.lower().replace("/", "_").replace(" ", "_") for c in RAW_COLUMNS}

NUMERIC_COLUMNS = ["Sales", "Units", "Gross Profit", "Cost"]
DATE_COLUMNS = ["Order Date", "Ship Date"]
DATE_FORMAT = "%d-%m-%Y"  # DD-MM-YYYY, parsed explicitly (never inferred)

# Tolerances
RECONCILIATION_TOL = 0.01      # currency units: |Sales - Cost - Gross Profit|
UNIT_ECONOMICS_TOL = 1e-6      # currency units per unit: price/cost "constant" test
MARGIN_TOL_PP = 1e-6           # percentage points

# Approved analytical assumptions (DECISION_LOG.md D-07, D-08, D-22)
MIN_PERIODS_FOR_VOLATILITY = 6
RISK_THRESHOLDS_PCT = {"critical": 15.0, "high": 30.0}  # moderate = 30% to benchmark
PARETO_THRESHOLD = 0.80
MATERIAL_MARGIN_GAP_PP = 5.0     # cost review only if margin is >= 5 pp below benchmark (D-22)
MIN_RECORDS_FOR_REVIEW = 30      # fewer rows -> "Insufficient evidence - monitor" (D-22)
