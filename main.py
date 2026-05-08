from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.orchestrator import ReviewAnalysisOrchestrator
from src.utils import read_reviews_csv


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="多 Agent 电商用户评价分析与优化助手")
    parser.add_argument("--input", "-i", required=True, help="输入 CSV 文件路径")
    parser.add_argument("--output", "-o", default="outputs/report.md", help="Markdown 报告输出路径")
    parser.add_argument("--json-output", default=None, help="JSON 结构化结果输出路径")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    reviews = read_reviews_csv(args.input)
    orchestrator = ReviewAnalysisOrchestrator()
    result = orchestrator.run(reviews)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(result.markdown_report, encoding="utf-8")

    print(f"Markdown 报告已生成：{output_path}")

    if args.json_output:
        json_path = Path(args.json_output)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(result.model_dump(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"JSON 结果已生成：{json_path}")


if __name__ == "__main__":
    main()
