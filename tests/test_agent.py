from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analyzer import analyze_logs
from src.loaders import load_logs, validate_logs
from src.recommendations import generate_recommendations
from src.report import build_markdown_report


SAMPLE_ROWS = [
    {
        "timestamp": "2026-05-20T09:00:00",
        "user_id": "u_1",
        "feature": "chat",
        "prompt_name": "general_chat",
        "model": "gpt-4o-mini",
        "input_tokens": 100,
        "output_tokens": 50,
        "cost_usd": 0.01,
    },
    {
        "timestamp": "2026-05-21T09:00:00",
        "user_id": "u_2",
        "feature": "analysis",
        "prompt_name": "deep_analysis",
        "model": "gpt-4o",
        "input_tokens": 1000,
        "output_tokens": 500,
        "cost_usd": 0.10,
    },
    {
        "timestamp": "2026-05-21T10:00:00",
        "user_id": "u_2",
        "feature": "analysis",
        "prompt_name": "deep_analysis",
        "model": "gpt-4o",
        "input_tokens": 1200,
        "output_tokens": 600,
        "cost_usd": 0.12,
    },
]


class AgentTestCase(unittest.TestCase):
    def test_csv_loading_and_analysis(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "logs.csv"
            pd.DataFrame(SAMPLE_ROWS).to_csv(csv_path, index=False)

            logs = load_logs(str(csv_path))
            analysis = analyze_logs(logs, growth_threshold=0.5, top_n=2)

            self.assertEqual(analysis.total_calls, 3)
            self.assertEqual(analysis.total_tokens, 3450)
            self.assertEqual(len(analysis.anomalies), 1)
            self.assertEqual(analysis.top_users.iloc[0]["name"], "u_2")

    def test_sqlite_loading(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "logs.db"
            with sqlite3.connect(db_path) as connection:
                pd.DataFrame(SAMPLE_ROWS).to_sql(
                    "llm_logs",
                    connection,
                    index=False,
                    if_exists="replace",
                )

            logs = load_logs(str(db_path), table="llm_logs")

            self.assertEqual(len(logs), 3)
            self.assertAlmostEqual(logs["cost_usd"].sum(), 0.23)

    def test_missing_columns_raise_clear_error(self) -> None:
        frame = pd.DataFrame([{"timestamp": "2026-05-20T09:00:00"}])

        with self.assertRaisesRegex(ValueError, "Missing required columns"):
            validate_logs(frame)

    def test_empty_logs_generate_readable_report(self) -> None:
        frame = pd.DataFrame(
            columns=[
                "timestamp",
                "user_id",
                "feature",
                "prompt_name",
                "model",
                "input_tokens",
                "output_tokens",
                "cost_usd",
            ]
        )
        logs = validate_logs(frame)
        analysis = analyze_logs(logs)
        recommendations = generate_recommendations(analysis)
        report = build_markdown_report(analysis, recommendations)

        self.assertIn("总调用量：0", report)
        self.assertIn("当前日志为空", report)

    def test_recommendations_include_anomaly_and_prompt(self) -> None:
        logs = validate_logs(pd.DataFrame(SAMPLE_ROWS))
        analysis = analyze_logs(logs, growth_threshold=0.5, top_n=2)
        recommendations = generate_recommendations(analysis)
        combined = "\n".join(recommendations)

        self.assertIn("异常增长", combined)
        self.assertIn("最高成本 prompt", combined)


if __name__ == "__main__":
    unittest.main()
