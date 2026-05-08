# 多 Agent 驱动的电商用户评价分析与优化助手

这是一个可直接运行的完整 Python 项目，用于对电商用户评价进行清洗、情感判断、方面/痛点提取、聚类归因、优化建议生成和自动回复模板生成。

项目提供三种使用方式：

1. **Streamlit 网页界面**：适合业务人员上传 CSV 后直接看报告。
2. **FastAPI 后端接口**：适合集成到现有电商系统、BI 平台或运营后台。
3. **CLI 命令行**：适合批处理、定时任务或数据分析脚本调用。

即使没有 OpenAI API Key，项目也会使用内置规则模型完成分析；配置 API Key 后，会在总结和优化建议阶段使用 LLM 增强输出。

---

## 目录结构

```text
multi_agent_review_assistant/
├─ README.md
├─ requirements.txt
├─ .env.example
├─ main.py                  # CLI 入口
├─ api.py                   # FastAPI 服务
├─ app.py                   # Streamlit 界面
├─ data/
│  └─ sample_reviews.csv
├─ outputs/
├─ src/
│  ├─ __init__.py
│  ├─ config.py
│  ├─ llm.py
│  ├─ schemas.py
│  ├─ utils.py
│  ├─ orchestrator.py
│  └─ agents/
│     ├─ __init__.py
│     ├─ base.py
│     ├─ cleaner.py
│     ├─ sentiment.py
│     ├─ aspect.py
│     ├─ topic.py
│     ├─ insight.py
│     ├─ optimizer.py
│     └─ report.py
└─ tests/
   └─ test_pipeline.py
```

---

## 快速开始

### 1. 创建环境

```bash
cd multi_agent_review_assistant
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 可选：配置 OpenAI API Key

```bash
cp .env.example .env
```

然后编辑 `.env`：

```text
OPENAI_API_KEY=你的_key
OPENAI_MODEL=gpt-4.1-mini
```

不配置也能运行，只是总结和优化建议会走规则兜底。

---

## 命令行运行

```bash
python main.py --input data/sample_reviews.csv --output outputs/report.md
```

也可以输出 JSON：

```bash
python main.py --input data/sample_reviews.csv --json-output outputs/result.json
```

---

## 启动网页界面

```bash
streamlit run app.py
```

打开浏览器后上传 CSV，或直接使用内置样例数据。

---

## 启动 API 服务

```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

访问：

```text
GET  /health
POST /analyze
```

请求示例：

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "reviews": [
      {"review_id":"1","product_id":"P001","rating":2,"content":"物流太慢，包装也破了，但是客服态度还可以"},
      {"review_id":"2","product_id":"P001","rating":5,"content":"质量很好，发货快，下次还会买"}
    ]
  }'
```

---

## CSV 字段说明

推荐 CSV 包含以下列，大小写不敏感：

| 字段 | 是否必需 | 说明 |
|---|---:|---|
| review_id | 否 | 评价 ID，不提供会自动生成 |
| product_id | 否 | 商品 ID |
| user_id | 否 | 用户 ID |
| rating | 否 | 星级评分，通常为 1-5 |
| content | 是 | 评价正文 |
| created_at | 否 | 评价时间 |
| order_id | 否 | 订单 ID |

如果你的 CSV 使用中文列名，系统会自动映射：

- `评论内容` / `评价内容` / `内容` → `content`
- `评分` / `星级` → `rating`
- `商品ID` / `商品编号` → `product_id`
- `用户ID` / `买家ID` → `user_id`
- `评价时间` / `评论时间` → `created_at`

---

## 多 Agent 工作流

```text
DataCleanerAgent
  ↓
SentimentAgent
  ↓
AspectAgent
  ↓
TopicAgent
  ↓
InsightAgent
  ↓
OptimizerAgent
  ↓
ReportAgent
```

各 Agent 的职责：

1. **DataCleanerAgent**：字段映射、去重、空值处理、文本归一化。
2. **SentimentAgent**：根据评分、正负词典、否定词和强度词判断情感。
3. **AspectAgent**：识别物流、质量、价格、客服、包装、功能、售后等方面。
4. **TopicAgent**：抽取高频词、问题主题，并在 scikit-learn 可用时执行 TF-IDF 聚类。
5. **InsightAgent**：汇总好评率、差评率、方面问题率、核心痛点和机会点。
6. **OptimizerAgent**：生成商品、运营、客服、物流、页面转化等优化建议和回复模板。
7. **ReportAgent**：输出 Markdown 报告和 JSON 结构化结果。

---

## 适合扩展的方向

- 接入真实订单、退货、客服工单数据。
- 替换 AspectAgent 为训练好的分类模型。
- 将结果写入数据库或 BI 看板。
- 将 OptimizerAgent 连接到工单系统，自动派发改善任务。
- 根据不同品类维护独立方面词库。
