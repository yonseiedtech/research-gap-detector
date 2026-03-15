"""교육공학 리서치갭 탐지기 - Streamlit 메인 앱"""

import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv

load_dotenv()

from agents.search_agent import SearchAgent
from agents.analysis_agent import AnalysisAgent
from agents.gap_agent import GapAgent

st.set_page_config(
    page_title="교육공학 리서치갭 탐지기",
    page_icon="🔬",
    layout="wide",
)

st.title("🔬 교육공학 리서치갭 탐지기")
st.caption("Semantic Scholar 기반 논문 검색 → LLM 분석 → 교차분석 갭 탐지")

# ── 사이드바 설정 ──
with st.sidebar:
    st.header("⚙️ 설정")

    llm_provider = os.getenv("LLM_PROVIDER", "openai")
    has_api_key = bool(os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"))

    if has_api_key:
        st.success(f"LLM: {llm_provider} ✓")
    else:
        st.warning("API 키 미설정 → 온톨로지 기반 분석 모드")
        st.caption(".env 파일에 OPENAI_API_KEY 또는 ANTHROPIC_API_KEY 설정")

    max_papers = st.slider("최대 논문 수", 20, 200, 80, step=20)

    year_options = ["전체", "최근 3년", "최근 5년", "최근 10년", "직접 입력"]
    year_choice = st.selectbox("연도 범위", year_options, index=2)

    year_range = None
    if year_choice == "최근 3년":
        year_range = "2023-2026"
    elif year_choice == "최근 5년":
        year_range = "2021-2026"
    elif year_choice == "최근 10년":
        year_range = "2016-2026"
    elif year_choice == "직접 입력":
        col1, col2 = st.columns(2)
        y_start = col1.number_input("시작년도", 2000, 2026, 2020)
        y_end = col2.number_input("종료년도", 2000, 2026, 2026)
        year_range = f"{y_start}-{y_end}"

# ── 메인 입력 ──
col_input, col_btn = st.columns([4, 1])
with col_input:
    keyword = st.text_input(
        "검색 키워드",
        placeholder="예: 생성형AI 교육, self-regulated learning, 플립러닝",
        label_visibility="collapsed",
    )
with col_btn:
    run_btn = st.button("🔍 분석 시작", type="primary", use_container_width=True)

st.markdown("---")

# ── 분석 실행 ──
if run_btn and keyword:
    progress_bar = st.progress(0)
    status_text = st.empty()

    def update_progress(pct, msg):
        progress_bar.progress(min(pct, 1.0))
        status_text.text(msg)

    # Phase 1: 검색
    with st.spinner("논문 검색 중..."):
        search_agent = SearchAgent()
        search_result = search_agent.run(
            keyword, max_papers=max_papers, year_range=year_range,
            progress_callback=update_progress,
        )

    papers = search_result["papers"]
    if not papers:
        st.error("검색 결과가 없습니다. 다른 키워드를 시도해주세요.")
        st.stop()

    # Phase 2: 분석
    with st.spinner("논문 분석 중..."):
        analysis_agent = AnalysisAgent()
        analyzed_df = analysis_agent.run(papers, progress_callback=update_progress)
        trend = analysis_agent.compute_trend(analyzed_df)

    # Phase 3: 갭 탐지
    with st.spinner("리서치갭 탐지 중..."):
        gap_agent = GapAgent()
        gap_result = gap_agent.run(analyzed_df, keyword, progress_callback=update_progress)

    progress_bar.progress(1.0)
    status_text.text("✅ 분석 완료!")

    # ── 결과 표시 ──

    # 요약 메트릭
    st.subheader("📊 분석 요약")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("검색된 논문", f"{search_result['total_found']}편")
    m2.metric("확장 키워드", f"{len(search_result['expanded_keywords'])}개")
    total_gaps = sum(len(v) for v in gap_result["gaps"].values())
    m3.metric("탐지된 갭", f"{total_gaps}개")
    m4.metric("분석 모드", "LLM" if has_api_key else "온톨로지")

    # 확장 키워드 표시
    with st.expander("🔑 확장된 키워드"):
        st.write(", ".join(search_result["expanded_keywords"]))

    # 탭 구성
    tab_trend, tab_gap, tab_matrix, tab_papers = st.tabs(
        ["📈 연구 트렌드", "🎯 리서치갭", "📋 교차분석", "📄 논문 목록"]
    )

    # ── 탭 1: 연구 트렌드 ──
    with tab_trend:
        col_left, col_right = st.columns(2)

        with col_left:
            # 연도별 논문 수
            if trend["yearly"]:
                yearly_df = pd.DataFrame(
                    list(trend["yearly"].items()), columns=["연도", "논문 수"]
                ).sort_values("연도")
                fig_year = px.bar(
                    yearly_df, x="연도", y="논문 수",
                    title="연도별 논문 수", color_discrete_sequence=["#4C78A8"]
                )
                st.plotly_chart(fig_year, use_container_width=True)

            # 주요 주제
            if trend["top_topics"]:
                topic_df = pd.DataFrame(
                    list(trend["top_topics"].items()), columns=["주제", "빈도"]
                ).head(8)
                fig_topic = px.bar(
                    topic_df, x="빈도", y="주제", orientation="h",
                    title="주요 연구 주제", color_discrete_sequence=["#F58518"]
                )
                fig_topic.update_layout(yaxis=dict(autorange="reversed"))
                st.plotly_chart(fig_topic, use_container_width=True)

        with col_right:
            # 방법론 분포
            if trend["top_methods"]:
                method_df = pd.DataFrame(
                    list(trend["top_methods"].items()), columns=["방법론", "빈도"]
                )
                fig_method = px.pie(
                    method_df, values="빈도", names="방법론",
                    title="연구 방법론 분포"
                )
                st.plotly_chart(fig_method, use_container_width=True)

            # 연구 대상 분포
            if trend["top_populations"]:
                pop_df = pd.DataFrame(
                    list(trend["top_populations"].items()), columns=["대상", "빈도"]
                )
                fig_pop = px.pie(
                    pop_df, values="빈도", names="대상",
                    title="연구 대상 분포"
                )
                st.plotly_chart(fig_pop, use_container_width=True)

    # ── 탭 2: 리서치갭 ──
    with tab_gap:
        st.markdown(f"**{gap_result['summary']}**")

        gap_types = [
            ("🔧 방법론적 갭", "methodological_gaps", "#E45756"),
            ("📚 이론적 갭", "theoretical_gaps", "#4C78A8"),
            ("🌍 맥락적 갭", "contextual_gaps", "#72B7B2"),
        ]

        for title, key, color in gap_types:
            gaps = gap_result["gaps"].get(key, [])
            if gaps:
                st.subheader(title)
                for i, gap in enumerate(gaps):
                    priority = gap.get("priority", "medium")
                    priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(priority, "⚪")

                    with st.container():
                        st.markdown(
                            f"{priority_emoji} **{gap.get('gap', '')}**"
                        )
                        if gap.get("evidence"):
                            st.caption(f"근거: {gap['evidence']}")
                        if gap.get("suggestion"):
                            st.info(f"💡 연구 제안: {gap['suggestion']}")
                        st.markdown("---")

    # ── 탭 3: 교차분석 매트릭스 ──
    with tab_matrix:
        matrices = gap_result.get("matrices", {})

        if "topic_method" in matrices and not matrices["topic_method"].empty:
            st.subheader("주제 × 방법론")
            matrix = matrices["topic_method"]
            fig_hm = go.Figure(data=go.Heatmap(
                z=matrix.values,
                x=matrix.columns.tolist(),
                y=matrix.index.tolist(),
                colorscale="YlOrRd",
                text=matrix.values,
                texttemplate="%{text}",
            ))
            fig_hm.update_layout(height=max(300, len(matrix) * 40))
            st.plotly_chart(fig_hm, use_container_width=True)

        if "topic_population" in matrices and not matrices["topic_population"].empty:
            st.subheader("주제 × 연구대상")
            matrix = matrices["topic_population"]
            fig_hm2 = go.Figure(data=go.Heatmap(
                z=matrix.values,
                x=matrix.columns.tolist(),
                y=matrix.index.tolist(),
                colorscale="YlGnBu",
                text=matrix.values,
                texttemplate="%{text}",
            ))
            fig_hm2.update_layout(height=max(300, len(matrix) * 40))
            st.plotly_chart(fig_hm2, use_container_width=True)

        if "method_technology" in matrices and not matrices["method_technology"].empty:
            st.subheader("방법론 × 기술")
            matrix = matrices["method_technology"]
            fig_hm3 = go.Figure(data=go.Heatmap(
                z=matrix.values,
                x=matrix.columns.tolist(),
                y=matrix.index.tolist(),
                colorscale="Viridis",
                text=matrix.values,
                texttemplate="%{text}",
            ))
            fig_hm3.update_layout(height=max(300, len(matrix) * 40))
            st.plotly_chart(fig_hm3, use_container_width=True)

    # ── 탭 4: 논문 목록 ──
    with tab_papers:
        display_cols = ["title", "year", "citationCount", "topic", "methodology", "population"]
        available_cols = [c for c in display_cols if c in analyzed_df.columns]
        st.dataframe(
            analyzed_df[available_cols].rename(columns={
                "title": "논문 제목",
                "year": "연도",
                "citationCount": "인용수",
                "topic": "주제",
                "methodology": "방법론",
                "population": "연구대상",
            }),
            use_container_width=True,
            height=600,
        )

        # CSV 다운로드
        csv = analyzed_df.to_csv(index=False, encoding="utf-8-sig")
        st.download_button(
            "📥 CSV 다운로드",
            csv,
            file_name=f"research_gap_{keyword}.csv",
            mime="text/csv",
        )

elif run_btn and not keyword:
    st.warning("키워드를 입력해주세요.")
