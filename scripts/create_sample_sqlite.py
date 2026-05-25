"""Create a sample SQLite database from data/llm_logs.csv."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "llm_logs.csv"
DB_PATH = ROOT / "data" / "llm_logs.db"


def main() -> None:
    frame = pd.read_csv(CSV_PATH)
    with sqlite3.connect(DB_PATH) as connection:
        frame.to_sql("llm_logs", connection, index=False, if_exists="replace")
    print(f"SQLite sample written to {DB_PATH}")


if __name__ == "__main__":
    main()
