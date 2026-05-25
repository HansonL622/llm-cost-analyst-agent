# LLM Cost Analyst Agent

一个轻量级 LLM 成本监控 Agent，用来读取 LLM 调用日志，分析每日 token 与成本变化，识别异常增长，并生成面向 AI 产品经理的 Markdown 成本报告。

## 功能

- 读取 CSV / SQLite 日志
- 统计每日调用量、输入 token、输出 token、总 token 和成本
- 检测日成本异常增长
- 找出最贵的用户、功能、prompt 和模型
- 使用本地规则生成产品建议
- 输出 Markdown 报告，适合作为日报、周报或项目作品集展示

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python agent.py --data data/llm_logs.csv --output reports/daily_cost_report.md
```

运行成功后会生成：

```text
reports/daily_cost_report.md
```

## SQLite 示例

SQLite 表需要使用同样的字段结构。默认表名是 `llm_logs`。

```bash
python scripts/create_sample_sqlite.py
python agent.py --data data/llm_logs.db --table llm_logs --output reports/daily_cost_report.md
```

## 日志字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `timestamp` | datetime | 调用时间 |
| `user_id` | string | 用户 ID |
| `feature` | string | 产品功能 |
| `prompt_name` | string | prompt 或任务名称 |
| `model` | string | 模型名称 |
| `input_tokens` | integer | 输入 token 数 |
| `output_tokens` | integer | 输出 token 数 |
| `cost_usd` | float | 本次调用成本，单位美元 |

## CLI 参数

| 参数 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `--data` | 是 | 无 | CSV / SQLite / DB 文件路径 |
| `--output` | 是 | 无 | Markdown 报告输出路径 |
| `--table` | 否 | `llm_logs` | SQLite 表名 |
| `--growth-threshold` | 否 | `0.5` | 异常增长阈值，`0.5` 表示 50% |
| `--top-n` | 否 | `5` | 成本排行展示数量 |

## 测试

```bash
python -m unittest
```

## 项目结构

```text
.
├── agent.py
├── data/
│   └── llm_logs.csv
├── reports/
│   └── .gitkeep
├── scripts/
│   └── create_sample_sqlite.py
├── src/
│   ├── analyzer.py
│   ├── loaders.py
│   ├── recommendations.py
│   └── report.py
└── tests/
    └── test_agent.py
```

## 设计说明

v1 默认使用本地规则生成建议，不依赖 OpenAI API，也不访问外部网络。这样项目可以稳定复现，适合作为 AI 产品经理理解模型成本、调用量和使用效率的展示项目。
