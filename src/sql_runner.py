"""Run every named query in sql/*.sql with DuckDB; save results to outputs/tables/sql/.

Usage: python -m src.sql_runner
"""
from __future__ import annotations

import re

import duckdb
import pandas as pd

from src import config

SQL_DIR = config.ROOT / "sql"
OUT = config.OUTPUTS_DIR / "tables" / "sql"


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    setup = (SQL_DIR / "00_setup.sql").read_text()
    for key, path in {"{VALIDATED_PATH}": config.PROCESSED_DIR / "validated_transactions.csv",
                      "{FACTORIES_PATH}": config.REFERENCE_DIR / "factories.csv",
                      "{MAPPING_PATH}": config.REFERENCE_DIR / "product_factory_mapping.csv"}.items():
        setup = setup.replace(key, path.as_posix())
    setup = re.sub(r"--.*", "", setup)
    for stmt in [s for s in setup.split(";") if s.strip()]:
        con.execute(stmt)
    return con


def load_queries() -> dict[str, str]:
    queries = {}
    for f in sorted(SQL_DIR.glob("*.sql")):
        if f.name.startswith("00_"):
            continue
        for block in re.split(r"(?m)^-- name: ", f.read_text())[1:]:
            name, body = block.split("\n", 1)
            queries[name.strip()] = body.strip().rstrip(";")
    return queries


def run_all() -> dict[str, pd.DataFrame]:
    con = connect()
    OUT.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, q in load_queries().items():
        results[name] = con.execute(q).df()
        num = results[name].select_dtypes("float").columns
        results[name][num] = results[name][num].round(6)   # stable files across runs
        if not name.startswith("q14b"):     # duplicate groups contain order keys; kept local
            results[name].to_csv(OUT / f"{name}.csv", index=False)
    return results


if __name__ == "__main__":
    for name, df in run_all().items():
        print(f"\n== {name} ({len(df)} rows)\n{df.head(6).to_string()}")
