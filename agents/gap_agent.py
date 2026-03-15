"""GapAgent: 교차분석 매트릭스로 리서치갭 탐지"""

import os
import json
import pandas as pd
import numpy as np


def _call_llm(prompt: str, system: str = "") -> str:
    """LLM 호출"""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider == "anthropic":
        from anthropic import Anthropic
        client = Anthropic()
        resp = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=3000,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text
    else:
        from openai import OpenAI
        client = OpenAI()
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.3,
            max_tokens=3000,
        )
        return resp.choices[0].message.content


GAP_SYSTEM = """You are a research gap analyst specializing in educational technology.
Identify research gaps from cross-tabulation analysis of existing literature.
Respond in Korean with clear, actionable research gap descriptions.
Always respond in valid JSON format only, no markdown."""

GAP_PROMPT = """다음은 "{keyword}" 관련 교육공학 논문의 교차분석 결과입니다.

## 교차분석 매트릭스 (주제 × 방법론)
{topic_method_matrix}

## 교차분석 매트릭스 (주제 × 연구대상)
{topic_pop_matrix}

## 교차분석 매트릭스 (방법론 × 기술)
{method_tech_matrix}

## 총 분석 논문 수: {total_papers}

위 매트릭스에서 빈도가 0이거나 매우 낮은 셀(빈 셀)을 중심으로 리서치갭을 식별해주세요.

다음 JSON 형식으로 응답해주세요:
{{
  "methodological_gaps": [
    {{"gap": "갭 설명", "evidence": "근거", "priority": "high/medium/low", "suggestion": "연구 제안"}}
  ],
  "theoretical_gaps": [
    {{"gap": "갭 설명", "evidence": "근거", "priority": "high/medium/low", "suggestion": "연구 제안"}}
  ],
  "contextual_gaps": [
    {{"gap": "갭 설명", "evidence": "근거", "priority": "high/medium/low", "suggestion": "연구 제안"}}
  ]
}}"""


class GapAgent:
    def __init__(self):
        self.use_llm = bool(os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"))

    def run(self, df: pd.DataFrame, keyword: str, progress_callback=None) -> dict:
        """교차분석 기반 리서치갭 탐지

        Returns:
            {
                "matrices": {교차분석 매트릭스들},
                "gaps": {3가지 유형별 갭},
                "summary": str,
            }
        """
        if df.empty:
            return {"matrices": {}, "gaps": {}, "summary": "분석할 논문이 없습니다."}

        if progress_callback:
            progress_callback(0.9, "교차분석 매트릭스 생성 중...")

        # 1) 교차분석 매트릭스 생성
        matrices = self._build_matrices(df)

        # 2) 빈 셀 탐지 (통계 기반)
        statistical_gaps = self._detect_empty_cells(matrices)

        # 3) LLM으로 갭 해석 또는 규칙 기반 분석
        if self.use_llm:
            gaps = self._interpret_gaps_with_llm(matrices, keyword, len(df))
        else:
            gaps = self._interpret_gaps_rule_based(statistical_gaps, keyword)

        if progress_callback:
            progress_callback(1.0, "리서치갭 분석 완료!")

        total_gaps = sum(len(v) for v in gaps.values())
        summary = f"총 {total_gaps}개의 리서치갭이 탐지되었습니다. "
        summary += f"(방법론적 {len(gaps.get('methodological_gaps', []))}개, "
        summary += f"이론적 {len(gaps.get('theoretical_gaps', []))}개, "
        summary += f"맥락적 {len(gaps.get('contextual_gaps', []))}개)"

        return {
            "matrices": matrices,
            "gaps": gaps,
            "summary": summary,
            "statistical_gaps": statistical_gaps,
        }

    def _build_matrices(self, df: pd.DataFrame) -> dict:
        """교차분석 매트릭스 생성"""
        matrices = {}

        # 주제 × 방법론
        if "topic" in df.columns and "methodology" in df.columns:
            topic_exploded = df.assign(
                topic=df["topic"].str.split(", ")
            ).explode("topic")
            matrices["topic_method"] = pd.crosstab(
                topic_exploded["topic"], topic_exploded["methodology"]
            )

        # 주제 × 연구대상
        if "topic" in df.columns and "population" in df.columns:
            topic_exploded = df.assign(
                topic=df["topic"].str.split(", ")
            ).explode("topic")
            matrices["topic_population"] = pd.crosstab(
                topic_exploded["topic"], topic_exploded["population"]
            )

        # 방법론 × 기술
        if "methodology" in df.columns and "technology" in df.columns:
            matrices["method_technology"] = pd.crosstab(
                df["methodology"], df["technology"]
            )

        return matrices

    def _detect_empty_cells(self, matrices: dict) -> list[dict]:
        """교차분석 매트릭스에서 빈 셀(0) 및 저빈도 셀 탐지"""
        gaps = []
        for matrix_name, matrix in matrices.items():
            if matrix.empty:
                continue
            total = matrix.values.sum()
            if total == 0:
                continue
            threshold = total * 0.02  # 전체의 2% 미만이면 갭

            for row in matrix.index:
                for col in matrix.columns:
                    val = matrix.loc[row, col]
                    if val <= threshold:
                        gaps.append({
                            "matrix": matrix_name,
                            "row": str(row),
                            "col": str(col),
                            "count": int(val),
                            "total": int(total),
                        })
        return gaps

    def _interpret_gaps_with_llm(self, matrices: dict, keyword: str, total_papers: int) -> dict:
        """LLM으로 갭 해석"""
        tm = matrices.get("topic_method", pd.DataFrame()).to_string() if "topic_method" in matrices else "데이터 없음"
        tp = matrices.get("topic_population", pd.DataFrame()).to_string() if "topic_population" in matrices else "데이터 없음"
        mt = matrices.get("method_technology", pd.DataFrame()).to_string() if "method_technology" in matrices else "데이터 없음"

        prompt = GAP_PROMPT.format(
            keyword=keyword,
            topic_method_matrix=tm,
            topic_pop_matrix=tp,
            method_tech_matrix=mt,
            total_papers=total_papers,
        )

        try:
            response = _call_llm(prompt, GAP_SYSTEM)
            text = response.strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[1] if "\n" in text else text[3:]
                text = text.rsplit("```", 1)[0]
            return json.loads(text.strip())
        except Exception:
            return self._interpret_gaps_rule_based(
                self._detect_empty_cells(matrices), keyword
            )

    def _interpret_gaps_rule_based(self, statistical_gaps: list[dict], keyword: str) -> dict:
        """규칙 기반 갭 해석 (LLM 없이)"""
        result = {
            "methodological_gaps": [],
            "theoretical_gaps": [],
            "contextual_gaps": [],
        }

        for gap in statistical_gaps[:15]:  # 상위 15개
            matrix = gap["matrix"]
            row = gap["row"]
            col = gap["col"]
            count = gap["count"]

            entry = {
                "gap": f"'{row}' × '{col}' 조합 연구 부족 (현재 {count}편)",
                "evidence": f"교차분석 매트릭스({matrix})에서 해당 셀의 빈도가 매우 낮음",
                "priority": "high" if count == 0 else "medium",
                "suggestion": f"'{keyword}' 분야에서 '{row}'와 '{col}'을 결합한 연구 수행 권장",
            }

            if matrix == "topic_method":
                result["methodological_gaps"].append(entry)
            elif matrix == "topic_population":
                result["contextual_gaps"].append(entry)
            elif matrix == "method_technology":
                result["theoretical_gaps"].append(entry)

        return result
