from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.orchestrator import ReviewAnalysisOrchestrator
from src.schemas import PipelineOutput, Review


app = FastAPI(
    title="多 Agent 电商用户评价分析与优化助手",
    version="1.0.0",
    description="评价清洗、情感分析、方面提取、主题聚类、业务洞察和优化建议生成。",
)


class AnalyzeRequest(BaseModel):
    reviews: list[Review] = Field(min_length=1)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=PipelineOutput)
def analyze(req: AnalyzeRequest) -> PipelineOutput:
    if not req.reviews:
        raise HTTPException(status_code=400, detail="reviews 不能为空")

    orchestrator = ReviewAnalysisOrchestrator()
    return orchestrator.run(req.reviews)
