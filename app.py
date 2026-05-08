from __future__ import annotations

import io
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.orchestrator import ReviewAnalysisOrchestrator
from src.utils import dataframe_to_reviews, read_reviews_csv


st.set_page_config(page_title="电商评价分析助手", layout="wide")

st.title("多 Agent 驱动的电商用户评价分析与优化助手")
st.caption("上传评价 CSV 后，系统会自动执行清洗、情感分析、方面提取、主题聚类、洞察生成和优化建议。")

with st.sidebar:
    st.header("数据输入")
    uploaded = st.file_uploader("上传 CSV 文件", type=["csv"])
    use_sample = st.checkbox("使用内置样例数据", value=uploaded is None)
    st.markdown("---")
    st.markdown("CSV 至少需要包含 `content` 或 `评论内容` 列。")

try:
    if uploaded is not None:
        df = pd.read_csv(uploaded)
    elif use_sample:
        df = pd.read_csv(Path("data/sample_reviews.csv"))
    else:
        st.stop()

    st.subheader("原始数据预览")
    st.dataframe(df.head(30), use_container_width=True)

    if st.button("开始分析", type="primary"):
        with st.spinner("多 Agent 正在分析评价..."):
            reviews = dataframe_to_reviews(df)
            result = ReviewAnalysisOrchestrator().run(reviews)

        summary = result.summary

        st.subheader("分析总览")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("评价总数", summary.get("total_reviews", 0))
        c2.metric("好评率", f"{summary.get('positive_rate', 0) * 100:.1f}%")
        c3.metric("中性率", f"{summary.get('neutral_rate', 0) * 100:.1f}%")
        c4.metric("差评率", f"{summary.get('negative_rate', 0) * 100:.1f}%")

        st.subheader("高频方面")
        top_aspects = pd.DataFrame(summary.get("top_aspects", []))
        if not top_aspects.empty:
            st.dataframe(top_aspects, use_container_width=True)

        st.subheader("主题聚类")
        if result.topics:
            for topic in result.topics:
                with st.expander(f"{topic.name}（{topic.size} 条）", expanded=False):
                    st.write("关键词：", "、".join(topic.top_terms))
                    for r in topic.representative_reviews:
                        st.write("- " + r)
        else:
            st.info("暂无足够数据形成主题。")

        st.subheader("核心洞察")
        if result.insights:
            for ins in result.insights:
                st.markdown(f"### {ins.title}")
                st.write(ins.description)
                st.write(f"严重程度：`{ins.severity}`")
                if ins.evidence:
                    st.write("证据：")
                    for e in ins.evidence:
                        st.write("- " + e)
        else:
            st.info("暂无明显风险洞察。")

        st.subheader("优化行动计划")
        for action in result.actions:
            with st.expander(f"[{action.priority}] {action.title}", expanded=True):
                st.write(f"负责人：{action.owner}")
                st.write(f"预期影响：{action.expected_impact}")
                st.write(f"指标：{action.metric}")
                for step in action.action_steps:
                    st.write("- " + step)

        st.subheader("客服回复模板")
        for t in result.reply_templates:
            with st.expander(t.scenario):
                st.write(f"语气：{t.tone}")
                st.write(t.template)

        st.subheader("Markdown 报告")
        st.download_button(
            "下载 Markdown 报告",
            data=result.markdown_report.encode("utf-8"),
            file_name="review_analysis_report.md",
            mime="text/markdown",
        )
        st.download_button(
            "下载 JSON 结果",
            data=json.dumps(result.model_dump(), ensure_ascii=False, indent=2).encode("utf-8"),
            file_name="review_analysis_result.json",
            mime="application/json",
        )
        st.markdown(result.markdown_report)

except Exception as e:
    st.error(f"分析失败：{e}")
