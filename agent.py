"""CLI entrypoint for the LLM cost analyst agent."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.analyzer import analyze_logs
from src.loaders import load_logs
from src.recommendations import generate_recommendations
from src.report import build_markdown_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze LLM usage logs and generate a Markdown cost report."
    )
    parser.add_argument(
        "--data",
        required=True,
        help="Path to a CSV, SQLite, or DB file containing LLM call logs.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to write the Markdown report.",
    )
    parser.add_argument(
        "--table",
        default="llm_logs",
        help="SQLite table name. Defaults to llm_logs.",
    )
    parser.add_argument(
        "--growth-threshold",
        type=float,
        default=0.5,
        help="Day-over-day cost growth threshold for anomaly detection. Defaults to 0.5.",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=5,
        help="Number of top cost drivers to include. Defaults to 5.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logs = load_logs(args.data, table=args.table)
    analysis = analyze_logs(
        logs,
        growth_threshold=args.growth_threshold,
        top_n=args.top_n,
    )
    recommendations = generate_recommendations(analysis)
    report = build_markdown_report(analysis, recommendations)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(f"Report written to {output_path}")


if __name__ == "__main__":
    main()
