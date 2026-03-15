"""Semantic Scholar Academic Graph API 래퍼"""

import time
import requests

BASE_URL = "https://api.semanticscholar.org/graph/v1"
SEARCH_URL = f"{BASE_URL}/paper/search"
FIELDS = "paperId,title,abstract,year,citationCount,authors,venue,fieldsOfStudy,publicationTypes"
RATE_LIMIT_DELAY = 1.0  # 초 (무료 티어 제한 대응)


class SemanticScholarClient:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        self._last_request_time = 0

    def _rate_limit(self):
        elapsed = time.time() - self._last_request_time
        if elapsed < RATE_LIMIT_DELAY:
            time.sleep(RATE_LIMIT_DELAY - elapsed)
        self._last_request_time = time.time()

    def search_papers(
        self, query: str, limit: int = 50, year_range: str | None = None, offset: int = 0
    ) -> dict:
        """논문 검색

        Args:
            query: 검색 키워드
            limit: 결과 수 (최대 100)
            year_range: 연도 범위 (예: "2019-2024")
            offset: 페이지네이션 오프셋

        Returns:
            {"total": int, "papers": list[dict]}
        """
        self._rate_limit()
        params = {
            "query": query,
            "limit": min(limit, 100),
            "offset": offset,
            "fields": FIELDS,
        }
        if year_range:
            params["year"] = year_range

        try:
            resp = self.session.get(SEARCH_URL, params=params, timeout=30)
            if resp.status_code == 429:
                time.sleep(5)
                resp = self.session.get(SEARCH_URL, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            return {"total": data.get("total", 0), "papers": data.get("data", [])}
        except requests.exceptions.Timeout:
            return {"total": 0, "papers": [], "error": "API 요청 시간 초과"}
        except requests.exceptions.RequestException as e:
            return {"total": 0, "papers": [], "error": f"API 오류: {str(e)}"}

    def search_multiple_queries(
        self, queries: list[str], limit_per_query: int = 30, year_range: str | None = None
    ) -> list[dict]:
        """여러 키워드로 검색 후 중복 제거하여 반환"""
        seen_ids = set()
        all_papers = []

        for query in queries:
            result = self.search_papers(query, limit=limit_per_query, year_range=year_range)
            for paper in result.get("papers", []):
                pid = paper.get("paperId")
                if pid and pid not in seen_ids:
                    seen_ids.add(pid)
                    all_papers.append(paper)

        return all_papers
