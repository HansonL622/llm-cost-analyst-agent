"""Data loading and schema validation for LLM usage logs."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

import pandas as pd


REQUIRED_COLUMNS = [
    "timestamp",
    "user_id",
    "feature",
    "prompt_name",
    "model",
    "input_tokens",
    "output_tokens",
    "cost_usd",
]


def load_logs(data_path: str, table: str = "llm_logs") -> pd.DataFrame:
    """Load logs from CSV or SQLite and return a validated DataFrame."""
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        frame = pd.read_csv(path)
    elif suffix in {".sqlite", ".db"}:
        frame = _read_sqlite(path, table)
    else:
        raise ValueError(
            f"Unsupported data file type '{suffix}'. Use .csv, .sqlite, or .db."
        )

    return validate_logs(frame)


def validate_logs(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate required columns and normalize core data types."""
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    normalized = frame.copy()
    normalized["timestamp"] = pd.to_datetime(normalized["timestamp"], errors="coerce")

    for column in ["input_tokens", "output_tokens", "cost_usd"]:
        normalized[column] = pd.to_numeric(normalized[column], errors="coerce")

    invalid_columns = _columns_with_nulls(
        normalized,
        ["timestamp", "input_tokens", "output_tokens", "cost_usd"],
    )
    if invalid_columns:
        raise ValueError(
            "Invalid values found in required typed columns: "
            + ", ".join(invalid_columns)
        )

    normalized["input_tokens"] = normalized["input_tokens"].astype(int)
    normalized["output_tokens"] = normalized["output_tokens"].astype(int)
    normalized["cost_usd"] = normalized["cost_usd"].astype(float)
    return normalized


def _read_sqlite(path: Path, table: str) -> pd.DataFrame:
    with sqlite3.connect(path) as connection:
        try:
            return pd.read_sql_query(f'SELECT * FROM "{table}"', connection)
        except Exception as exc:
            raise ValueError(
                f"Failed to read SQLite table '{table}' from {path}: {exc}"
            ) from exc


def _columns_with_nulls(frame: pd.DataFrame, columns: Iterable[str]) -> list[str]:
    return [column for column in columns if frame[column].isna().any()]
