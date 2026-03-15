"""AnalysisAgent: 논문 초록 분석 + 연구동향 트렌드 매핑"""

import json
import os
import pandas as pd
from utils.edu_ontology import classify_paper_dimensions


def _get_llm_client():
    """환경변수에 따라 LLM 클라이언트 반환"""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider == "anthropic":
        from anthropic import Anthropic
        return "anthropic", Anthropic()
    else:
        from openai import OpenAI
        return "openai", OpenAI()


def _call_llm(prompt: str, system: str = "") -> str:
    """LLM 호출 공통 함수"""
    provider, client = _get_llm_client()
    if provider == "anthropic":
        resp = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text
    else:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.2,
            max_tokens=2000,
        )
        return resp.choices[0].message.content


ANALYSIS_SYSTEM = """You are an educational technology research analyst.
Analyze the given paper abstract and extract structured information.
Always respond in valid JSON format only, no markdown."""

ANALYSIS_PROMPT = """Analyze this paper abstract and extract the following dimensions.
Return ONLY a JSON object with these keys:

- "topics": list of research topics (e.g., "flipped learning", "AI in education")
- "methodology": primary research methodology (e.g., "experimental", "survey", "case study", "meta-analysis", "design-based research")
- "population": target population (e.g., "undergraduate", "K-12", "teachers", "corporate")
- "technology": technologies used (e.g., "LMS", "VR", "chatbot", "LLM", "none")
- "theory": theoretical frameworks referenced (e.g., "self-determination theory", "cognitive load theory", "none")
- "findings_summary": one-sentence summary of key findings

Title: {title}
Abstract: {abstract}"""


class AnalysisAgent:
    def __init__(self):
        self.use_llm = bool(os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"))

    def run(self, papers: list[dict], progress_callback=None) -> pd.DataFrame:
        """논문 리스트를 분석하여 구조화된 DataFrame 반환"""
        analyzed = []
        total = len(papers)

        for i, paper in enumerate(papers):
            title = paper.get("title", "")
            abstract = paper.get("abstract", "")

            if self.use_llm and abstract:
                analysis = self._analyze_with_llm(title, abstract)
            else:
                analysis = self._analyze_with_ontology(abstract)

            analyzed.append({
                "paperId": paper.get("paperId", ""),
                "title": title,
                "year": paper.get("year"),
                "citationCount": paper.get("citationCount", 0),
                "topic": ", ".join(analysis.get("topics", [])),
                "methodology": analysis.get("methodology", "unknown"),
                "population": analysis.get("population", "unknown"),
                "technology": analysis.get("technology", "none"),
                "theory": analysis.get("theory", "none"),
                "findings": analysis.get("findings_summary", ""),
            })

            if progress_callback and total > 0:
                progress_callback(0.6 + 0.3 * (i + 1) / total, f"논문 분석 중 ({i+1}/{total})")

        return pd.DataFrame(analyzed)

    def _analyze_with_llm(self, title: str, abstract: str) -> dict:
        """LLM을 사용한 논문 분석"""
        try:
            prompt = ANALYSIS_PROMPT.format(title=title, abstract=abstract[:1500])
            response = _call_llm(prompt, ANALYSIS_SYSTEM)
            # JSON 파싱 (마크다운 코드블럭 제거)
            text = response.strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[1] if "\n" in text else text[3:]
                text = text.rsplit("```", 1)[0]
            return json.loads(text.strip())
        except Exception:
            return self._analyze_with_ontology(abstract)

    def _analyze_with_ontology(self, abstract: str) -> dict:
        """온톨로지 기반 키워드 매칭 분석 (LLM 없이)"""
        dims = classify_paper_dimensions(abstract)
        return {
            "topics": dims["topics"][:3] if dims["topics"] else ["unclassified"],
            "methodology": dims["methodologies"][0] if dims["methodologies"] else "unknown",
            "population": dims["populations"][0] if dims["populations"] else "unknown",
            "technology": "none",
            "theory": dims["frameworks"][0] if dims["frameworks"] else "none",
            "findings_summary": "",
        }

    def compute_trend(self, df: pd.DataFrame) -> dict:
        """연구 트렌드 통계 계산"""
        if df.empty:
            return {"yearly": {}, "top_topics": {}, "top_methods": {}, "top_populations": {}}

        # 연도별 논문 수
        yearly = df.groupby("year").size().to_dict() if "year" in df.columns else {}

        # 주제별 빈도
        all_topics = []
        for t in df["topic"].dropna():
            all_topics.extend([x.strip() for x in t.split(",") if x.strip()])
        top_topics = pd.Series(all_topics).value_counts().head(10).to_dict()

        # 방법론별 빈도
        top_methods = df["methodology"].value_counts().head(10).to_dict()

        # 대상별 빈도
        top_populations = df["population"].value_counts().head(10).to_dict()

        return {
            "yearly": {str(k): int(v) for k, v in yearly.items()},
            "top_topics": top_topics,
            "top_methods": top_methods,
            "top_populations": top_populations,
        }
