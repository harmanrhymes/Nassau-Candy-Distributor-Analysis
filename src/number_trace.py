"""Check that every number in a report traces to a pipeline output.

Builds the set of all numeric values in outputs/ (CSV + key_figures.json, rounded to
0-4 decimals, with absolute values) and reports any number in the document that is not
in that set and not in the documented allowlist below.

Usage: python -m src.number_trace reports/research_paper/research_paper.md
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

from src import config

# Numbers that are parameters, definitions or simple arithmetic on traced values.
ALLOWLIST = {
    # analytical parameters / thresholds / scenario inputs (stated assumptions)
    "0.01", "1", "5", "6", "10", "15", "20", "30", "50", "80", "100", "0.5", "25", "75", "1.0",
    # calendar / counts of items in the brief (18 columns, 18 RQs, 32 claims, 22 decisions, 83 tests)
    "18", "32", "22", "83", "2", "3", "4", "7", "9", "11", "12", "13", "14", "16", "17", "19", "21", "23", "24",
    "8", "2024", "2025", "2026", "2030", "1951", "1988", "1992", "1993", "1998", "2018", "2021", "2023",
    # derived in text from traced values (documented):
    "269",    # Kazookles GP at 30% margin: 1,205.75 x 0.30 - 92.75 = 268.98
    "427",    # Triple Dazzle Caramel + Milk Chocolate margin gap values: 162.90 + 263.88
    "10.17", "11.08",  # division margin volatility (margin_volatility.csv, 3 dp source)
    "11.3", "11.1", "11.2", "10.1", "10.2",  # section cross-references
}


def output_numbers() -> set[str]:
    vals: set[float] = set()
    for f in list((config.OUTPUTS_DIR / "tables").rglob("*.csv")) + list(config.VALIDATION_DIR.glob("*.csv")):
        if f.name in {"duplicate_candidates.csv", "date_anomalies.csv"}:
            continue
        df = pd.read_csv(f)
        for c in df.select_dtypes("number"):
            vals.update(df[c].dropna().astype(float).tolist())
    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            vals.add(float(o))
    walk(json.loads((config.OUTPUTS_DIR / "tables" / "key_figures.json").read_text()))
    out = set()
    for v in vals:
        for d in range(0, 5):
            for x in (v, abs(v)):
                out.add(f"{round(x, d):.{d}f}")
    return out


def document_numbers(text: str) -> list[str]:
    text = text.split("# References")[0]                     # citations are not data
    text = re.sub(r"`[^`]*`", "", text)                       # code / hashes / paths
    text = re.sub(r"\(\.\./[^)]*\)", "", text)               # image paths
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "", text)          # ISO dates
    text = re.sub(r"\b(?:D|R|RQ|O|X)-?\d+\b", "", text)          # decision / requirement IDs
    text = re.sub(r"\b(?:19|20)\d{2}\b(?!\.\d)", "", text)      # calendar years
    nums = re.findall(r"(?<![\w.])[−+-]?\d[\d,]*(?:\.\d+)?", text)
    return [n.replace(",", "").lstrip("+−-") for n in nums]


def check(path: str) -> list[str]:
    known = output_numbers() | ALLOWLIST
    missing = sorted({n for n in document_numbers(Path(path).read_text()) if n not in known},
                     key=lambda s: float(s))
    return missing


if __name__ == "__main__":
    bad = check(sys.argv[1])
    print("Untraceable numbers:", bad if bad else "none")
    sys.exit(1 if bad else 0)
