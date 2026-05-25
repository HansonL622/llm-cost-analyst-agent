"""Cost analysis logic for LLM usage logs."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class CostAnalysis:
    total_calls: int
    total_input_tokens: int
    total_output_tokens: int
    total_tokens: int
    total_cost_usd: float
    average_cost_per_call: float
    daily: pd.DataFrame
    anomalies: pd.DataFrame
    top_users: pd.DataFrame
    top_features: pd.DataFrame
    top_prompts: pd.DataFrame
    top_models: pd.DataFrame


def analyze_logs(
    logs: pd.DataFrame,
    growth_threshold: float = 0.5,
    top_n: int = 5,
) -> CostAnalysis:
    """Analyze cost, token usage, anomalies, and cost drivers."""
    if logs.empty:
        empty_daily = pd.DataFrame(
            columns=[
                "date",
                "calls",
                "input_tokens",
                "output_tokens",
                "total_tokens",
                "cost_usd",
                "previous_cost_usd",
                "cost_growth_rate",
                "is_anomaly",
            ]
        )
        empty_top = pd.DataFrame(columns=["name", "calls", "total_tokens", "cost_usd"])
        return CostAnalysis(
            total_calls=0,
            total_input_tokens=0,
            total_output_tokens=0,
            total_tokens=0,
            total_cost_usd=0.0,
            average_cost_per_call=0.0,
            daily=empty_daily,
            anomalies=empty_daily.copy(),
            top_users=empty_top.copy(),
            top_features=empty_top.copy(),
            top_prompts=empty_top.copy(),
            top_models=empty_top.copy(),
        )

    enriched = logs.copy()
    enriched["date"] = enriched["timestamp"].dt.date
    enriched["total_tokens"] = enriched["input_tokens"] + enriched["output_tokens"]

    daily = (
        enriched.groupby("date", as_index=False)
        .agg(
            calls=("timestamp", "count"),
            input_tokens=("input_tokens", "sum"),
            output_tokens=("output_tokens", "sum"),
            total_tokens=("total_tokens", "sum"),
            cost_usd=("cost_usd", "sum"),
        )
        .sort_values("date")
        .reset_index(drop=True)
    )
    daily["previous_cost_usd"] = daily["cost_usd"].shift(1)
    daily["cost_growth_rate"] = (
        (daily["cost_usd"] - daily["previous_cost_usd"]) / daily["previous_cost_usd"]
    )
    daily["cost_growth_rate"] = daily["cost_growth_rate"].replace(
        [float("inf"), -float("inf")], pd.NA
    )
    daily["is_anomaly"] = daily["cost_growth_rate"].fillna(0) >= growth_threshold

    total_calls = int(len(enriched))
    total_input_tokens = int(enriched["input_tokens"].sum())
    total_output_tokens = int(enriched["output_tokens"].sum())
    total_tokens = int(enriched["total_tokens"].sum())
    total_cost = float(enriched["cost_usd"].sum())

    return CostAnalysis(
        total_calls=total_calls,
        total_input_tokens=total_input_tokens,
        total_output_tokens=total_output_tokens,
        total_tokens=total_tokens,
        total_cost_usd=total_cost,
        average_cost_per_call=total_cost / total_calls if total_calls else 0.0,
        daily=daily,
        anomalies=daily[daily["is_anomaly"]].copy(),
        top_users=_top_cost_drivers(enriched, "user_id", top_n),
        top_features=_top_cost_drivers(enriched, "feature", top_n),
        top_prompts=_top_cost_drivers(enriched, "prompt_name", top_n),
        top_models=_top_cost_drivers(enriched, "model", top_n),
    )


def _top_cost_drivers(logs: pd.DataFrame, column: str, top_n: int) -> pd.DataFrame:
    ranking = (
        logs.groupby(column, as_index=False)
        .agg(
            calls=("timestamp", "count"),
            total_tokens=("total_tokens", "sum"),
            cost_usd=("cost_usd", "sum"),
        )
        .sort_values("cost_usd", ascending=False)
        .head(top_n)
        .rename(columns={column: "name"})
        .reset_index(drop=True)
    )
    return ranking
