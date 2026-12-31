"""Loads the clean survey into SQLite and prints the answer to every query."""
import re
import sqlite3
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def run_all() -> dict[str, pd.DataFrame]:
    with sqlite3.connect(":memory:") as db:
        pd.read_csv(HERE.parent / "data" / "survey_clean.csv").to_sql("survey", db, index=False)
        parts = re.split(r"-- name: (.+)", (HERE / "queries.sql").read_text(encoding="utf-8"))
        return {name.strip(): pd.read_sql(sql, db) for name, sql in zip(parts[1::2], parts[2::2])}


if __name__ == "__main__":
    for name, table in run_all().items():
        print(f"\n{name}\n{table.to_string(index=False)}")
