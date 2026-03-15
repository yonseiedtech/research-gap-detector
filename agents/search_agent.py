"""SearchAgent: 키워드 확장 + Semantic Scholar 논문 검색"""

import pandas as pd
from utils.edu_ontology import expand_keywords
from utils.semantic_scholar import SemanticScholarClient


class SearchAgent:
    def __init__(self):
        self.client = SemanticScholarClient()

    def run(
        self,
        user_keyword: str,
        max_papers: int = 100,
        year_range: str | None = None,
        progress_callback=None,
    ) -> dict:
        """키워드 확장 후 논문 검색 수행

        Returns:
            {
                "keyword": str,
                "expanded_keywords": list[str],
                "papers": list[dict],
                "papers_df": pd.DataFrame,
                "total_found": int,
            }
        """
        # 1) 키워드 확장
        expanded = expand_keywords(user_keyword)
        if progress_callback:
            progress_callback(0.1, f"키워드 확장 완료: {len(expanded)}개 → {expanded[:5]}...")

        # 2) 검색 쿼리 구성 (확장 키워드를 조합)
        queries = self._build_queries(expanded, user_keyword)
        if progress_callback:
            progress_callback(0.2, f"검색 쿼리 {len(queries)}개 생성")

        # 3) Semantic Scholar 검색
        limit_per_query = max(10, max_papers // len(queries)) if queries else 30
        papers = self.client.search_multiple_queries(
            queries, limit_per_query=limit_per_query, year_range=year_range
        )
        if progress_callback:
            progress_callback(0.5, f"논문 {len(papers)}편 수집 완료")

        # 4) 초록 없는 논문 필터링
        papers_with_abstract = [p for p in papers if p.get("abstract")]
        if progress_callback:
            progress_callback(0.6, f"초록 있는 논문 {len(papers_with_abstract)}편 선별")

        # 5) DataFrame 변환
        df = self._to_dataframe(papers_with_abstract)

        return {
            "keyword": user_keyword,
            "expanded_keywords": expanded,
            "papers": papers_with_abstract[:max_papers],
            "papers_df": df,
            "total_found": len(papers_with_abstract),
        }

    def _build_queries(self, expanded: list[str], original: str) -> list[str]:
        """검색 쿼리 리스트 생성"""
        queries = []
        # 원본 키워드 + education 조합
        queries.append(f"{original} education")
        # 확장 키워드 (상위 5개)
        for kw in expanded[:5]:
            if kw.lower() != original.lower():
                queries.append(kw)
        # 교육공학 맥락 쿼리
        queries.append(f"{original} educational technology")
        return list(dict.fromkeys(queries))  # 중복 제거

    def _to_dataframe(self, papers: list[dict]) -> pd.DataFrame:
        rows = []
        for p in papers:
            authors = ", ".join(a.get("name", "") for a in (p.get("authors") or [])[:3])
            rows.append({
                "paperId": p.get("paperId", ""),
                "title": p.get("title", ""),
                "year": p.get("year"),
                "authors": authors,
                "venue": p.get("venue", ""),
                "citationCount": p.get("citationCount", 0),
                "abstract": p.get("abstract", ""),
                "fieldsOfStudy": ", ".join(p.get("fieldsOfStudy") or []),
            })
        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.sort_values("citationCount", ascending=False).reset_index(drop=True)
        return df
