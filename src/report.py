"""Markdown report generation."""

from __future__ import annotations

from datetime import datetime

import pandas as pd

from src.analyzer import CostAnalysis


def build_markdown_report(
    analysis: CostAnalysis,
    recommendations: list[str],
) -> str:
    """Build a Markdown report from analysis outputs."""
    lines = [
        "# LLM 成本分析日报",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 总览摘要",
        "",
        f"- 总调用量：{analysis.total_calls:,}",
        f"- 输入 tokens：{analysis.total_input_tokens:,}",
        f"- 输出 tokens：{analysis.total_output_tokens:,}",
        f"- 总 tokens：{analysis.total_tokens:,}",
        f"- 总成本：${analysis.total_cost_usd:.2f}",
        f"- 单次调用平均成本：${analysis.average_cost_per_call:.4f}",
        "",
        "## 每日成本趋势",
        "",
        _format_daily_table(analysis.daily),
        "",
        "## 异常增长",
        "",
        _format_anomalies(analysis.anomalies),
        "",
        "## 主要成本来源",
        "",
        "### Top 用户",
        "",
        _format_ranking_table(analysis.top_users),
        "",
        "### Top 功能",
        "",
        _format_ranking_table(analysis.top_features),
        "",
        "### Top Prompt",
        "",
        _format_ranking_table(analysis.top_prompts),
        "",
        "### Top 模型",
        "",
        _format_ranking_table(analysis.top_models),
        "",
        "## 产品建议",
        "",
    ]
    lines.extend(f"- {recommendation}" for recommendation in recommendations)
    lines.append("")
    return "\n".join(lines)


def _format_daily_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "暂无每日成本数据。"

    display = frame.copy()
    display["date"] = display["date"].astype(str)
    display["cost_usd"] = display["cost_usd"].map(lambda value: f"${value:.2f}")
    display["previous_cost_usd"] = display["previous_cost_usd"].map(
        lambda value: "-" if pd.isna(value) else f"${value:.2f}"
    )
    display["cost_growth_rate"] = display["cost_growth_rate"].map(
        lambda value: "-" if pd.isna(value) else f"{value:.1%}"
    )
    display["is_anomaly"] = display["is_anomaly"].map(lambda value: "是" if value else "否")
    display = display.rename(
        columns={
            "date": "日期",
            "calls": "调用量",
            "input_tokens": "输入 tokens",
            "output_tokens": "输出 tokens",
            "total_tokens": "总 tokens",
            "cost_usd": "成本",
            "previous_cost_usd": "前日成本",
            "cost_growth_rate": "环比增长",
            "is_anomaly": "异常",
        }
    )
    return _to_markdown_table(display)


def _format_anomalies(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "未检测到超过阈值的成本异常增长。"

    lines = []
    for _, row in frame.iterrows():
        lines.append(
            f"- {row['date']}：成本 ${row['cost_usd']:.2f}，"
            f"较前一日增长 {row['cost_growth_rate']:.1%}。"
        )
    return "\n".join(lines)


def _format_ranking_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "暂无数据。"

    display = frame.copy()
    display["cost_usd"] = display["cost_usd"].map(lambda value: f"${value:.2f}")
    display = display.rename(
        columns={
            "name": "名称",
            "calls": "调用量",
            "total_tokens": "总 tokens",
            "cost_usd": "成本",
        }
    )
    return _to_markdown_table(display)


def _to_markdown_table(frame: pd.DataFrame) -> str:
    headers = [str(column) for column in frame.columns]
    rows = [[str(value) for value in row] for row in frame.to_numpy()]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(lines)
