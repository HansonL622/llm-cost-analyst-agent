"""Rule-based product recommendations for the cost report."""

from __future__ import annotations

from src.analyzer import CostAnalysis


def generate_recommendations(analysis: CostAnalysis) -> list[str]:
    """Generate deterministic product recommendations from analysis results."""
    if analysis.total_calls == 0:
        return [
            "当前日志为空。建议先接入线上调用日志，并确保记录用户、功能、prompt、模型、token 和成本字段。"
        ]

    recommendations: list[str] = []

    if not analysis.anomalies.empty:
        latest_anomaly = analysis.anomalies.iloc[-1]
        growth = latest_anomaly["cost_growth_rate"]
        recommendations.append(
            "发现日成本异常增长："
            f"{latest_anomaly['date']} 成本环比增长 {growth:.1%}。"
            "建议优先排查当天发布、活动流量、批处理任务或异常用户调用。"
        )

    if not analysis.top_features.empty:
        feature = analysis.top_features.iloc[0]
        share = feature["cost_usd"] / analysis.total_cost_usd
        if share >= 0.35:
            recommendations.append(
                f"功能 `{feature['name']}` 贡献了 {share:.1%} 的总成本。"
                "建议检查该功能是否存在重复调用、过长上下文或可缓存结果。"
            )

    if not analysis.top_prompts.empty:
        prompt = analysis.top_prompts.iloc[0]
        recommendations.append(
            f"最高成本 prompt 是 `{prompt['name']}`，累计成本 ${prompt['cost_usd']:.2f}。"
            "建议压缩 system prompt、减少无效上下文，并评估是否可拆分为更便宜的链路。"
        )

    if not analysis.top_models.empty:
        model = analysis.top_models.iloc[0]
        model_name = str(model["name"]).lower()
        if any(keyword in model_name for keyword in ["gpt-4", "opus", "large"]):
            recommendations.append(
                f"模型 `{model['name']}` 是当前最高成本模型。"
                "建议筛选低风险场景，评估切换到更低成本模型或增加模型路由策略。"
            )

    if not analysis.top_users.empty:
        user = analysis.top_users.iloc[0]
        share = user["cost_usd"] / analysis.total_cost_usd
        if share >= 0.25:
            recommendations.append(
                f"用户 `{user['name']}` 占总成本 {share:.1%}。"
                "建议确认是否为高价值客户、内部测试账号或异常自动化调用。"
            )

    if not recommendations:
        recommendations.append(
            "未发现明显异常。建议继续监控每日成本、Top 功能和高成本 prompt，建立固定周报机制。"
        )

    return recommendations
