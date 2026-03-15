"""교육공학 도메인 온톨로지 및 키워드 매핑"""

# 교육공학 주요 연구 주제 분류 체계
RESEARCH_TOPICS = {
    "학습설계": [
        "instructional design", "learning design", "curriculum design",
        "backward design", "ADDIE", "SAM model", "rapid prototyping",
        "learning objectives", "competency-based design",
    ],
    "교수학습방법": [
        "flipped learning", "blended learning", "project-based learning",
        "problem-based learning", "cooperative learning", "peer instruction",
        "gamification", "game-based learning", "simulation-based learning",
        "inquiry-based learning", "experiential learning", "microlearning",
    ],
    "테크놀로지활용교육": [
        "educational technology", "e-learning", "mobile learning",
        "virtual reality", "augmented reality", "metaverse education",
        "AI in education", "learning analytics", "adaptive learning",
        "intelligent tutoring system", "chatbot education", "LLM education",
        "generative AI education", "MOOC", "open educational resources",
    ],
    "학습평가": [
        "formative assessment", "summative assessment", "authentic assessment",
        "performance assessment", "portfolio assessment", "rubric",
        "learning analytics assessment", "automated assessment",
        "peer assessment", "self-assessment", "diagnostic assessment",
    ],
    "학습자특성": [
        "self-regulated learning", "self-directed learning", "motivation",
        "self-efficacy", "learning engagement", "cognitive load",
        "learning style", "metacognition", "epistemic beliefs",
        "academic emotion", "grit", "growth mindset",
    ],
    "교수자역량": [
        "teacher professional development", "TPACK", "digital literacy",
        "teacher efficacy", "teacher belief", "pedagogical content knowledge",
        "teacher training", "faculty development",
    ],
    "학습환경": [
        "learning environment", "online learning environment",
        "collaborative learning environment", "learning management system",
        "learning space design", "smart classroom", "maker space",
        "community of inquiry",
    ],
    "특수맥락교육": [
        "higher education", "K-12 education", "corporate training",
        "medical education", "STEM education", "language learning",
        "special education", "multicultural education", "global education",
    ],
}

# 연구 방법론 분류
METHODOLOGIES = {
    "양적연구": [
        "experimental", "quasi-experimental", "survey", "correlation",
        "regression", "structural equation modeling", "SEM",
        "meta-analysis", "randomized controlled trial", "RCT",
        "ANOVA", "t-test", "factor analysis",
    ],
    "질적연구": [
        "case study", "phenomenology", "grounded theory", "ethnography",
        "narrative inquiry", "action research", "content analysis",
        "thematic analysis", "interview", "focus group",
    ],
    "혼합연구": [
        "mixed methods", "sequential explanatory", "sequential exploratory",
        "convergent design", "embedded design",
    ],
    "설계기반연구": [
        "design-based research", "DBR", "design experiment",
        "design science research", "educational design research",
    ],
    "문헌연구": [
        "systematic review", "literature review", "scoping review",
        "bibliometric analysis", "content analysis",
    ],
    "학습분석": [
        "learning analytics", "educational data mining", "log analysis",
        "social network analysis", "discourse analysis", "text mining",
        "natural language processing",
    ],
}

# 연구 대상 분류
TARGET_POPULATIONS = {
    "초중등학생": ["K-12", "elementary", "middle school", "high school", "primary", "secondary"],
    "대학생": ["undergraduate", "college student", "university student", "higher education student"],
    "대학원생": ["graduate student", "doctoral student", "master student"],
    "교수자": ["teacher", "instructor", "faculty", "professor", "educator"],
    "직장인": ["employee", "corporate learner", "workplace", "professional development"],
    "성인학습자": ["adult learner", "lifelong learning", "continuing education"],
    "특수학습자": ["special needs", "disability", "gifted", "at-risk student"],
}

# 이론적 프레임워크
THEORETICAL_FRAMEWORKS = {
    "구성주의": ["constructivism", "social constructivism", "constructionism"],
    "인지주의": ["cognitive load theory", "dual coding", "multimedia learning", "schema theory"],
    "사회문화이론": ["sociocultural theory", "zone of proximal development", "scaffolding", "community of practice"],
    "자기조절학습이론": ["self-regulated learning", "self-determination theory", "SDT", "metacognition"],
    "동기이론": ["expectancy-value", "ARCS model", "flow theory", "achievement goal theory", "intrinsic motivation"],
    "기술수용모델": ["TAM", "UTAUT", "technology acceptance", "innovation diffusion"],
    "활동이론": ["activity theory", "CHAT", "expansive learning"],
    "연결주의": ["connectivism", "networked learning", "personal learning network"],
    "경험학습이론": ["experiential learning", "Kolb", "reflection", "transformative learning"],
}

# 한국어 → 영어 키워드 매핑 (사용자 입력 지원)
KO_EN_KEYWORD_MAP = {
    "플립러닝": "flipped learning",
    "거꾸로학습": "flipped learning",
    "블렌디드러닝": "blended learning",
    "혼합학습": "blended learning",
    "프로젝트기반학습": "project-based learning",
    "문제기반학습": "problem-based learning",
    "게이미피케이션": "gamification",
    "학습분석": "learning analytics",
    "적응학습": "adaptive learning",
    "가상현실": "virtual reality education",
    "증강현실": "augmented reality education",
    "메타버스": "metaverse education",
    "인공지능교육": "AI in education",
    "생성형AI": "generative AI education",
    "자기조절학습": "self-regulated learning",
    "자기주도학습": "self-directed learning",
    "교수설계": "instructional design",
    "학습설계": "learning design",
    "인지부하": "cognitive load",
    "학습동기": "learning motivation",
    "자기효능감": "self-efficacy",
    "교수역량": "teacher professional development",
    "디지털리터러시": "digital literacy",
    "온라인학습": "online learning",
    "이러닝": "e-learning",
    "모바일학습": "mobile learning",
    "협력학습": "cooperative learning",
    "형성평가": "formative assessment",
    "루브릭": "rubric assessment",
    "MOOC": "MOOC",
    "TPACK": "TPACK",
    "설계기반연구": "design-based research",
    "교육데이터마이닝": "educational data mining",
    "마이크로러닝": "microlearning",
    "스마트교실": "smart classroom",
    "메이커교육": "maker education",
    "코딩교육": "coding education",
    "컴퓨팅사고": "computational thinking",
    "학습환경": "learning environment",
    "LMS": "learning management system",
    "챗봇": "chatbot education",
    "지능형튜터링": "intelligent tutoring system",
}


def expand_keywords(user_keyword: str) -> list[str]:
    """사용자 키워드를 확장하여 검색 키워드 리스트 반환"""
    keywords = []
    normalized = user_keyword.strip().replace(" ", "")

    # 한국어 매핑 확인
    if normalized in KO_EN_KEYWORD_MAP:
        keywords.append(KO_EN_KEYWORD_MAP[normalized])

    # 온톨로지에서 관련 키워드 탐색
    user_lower = user_keyword.lower().strip()
    for category, terms in {**RESEARCH_TOPICS, **METHODOLOGIES, **THEORETICAL_FRAMEWORKS}.items():
        for term in terms:
            if user_lower in term.lower() or term.lower() in user_lower:
                keywords.append(term)

    # 원본 키워드 포함
    keywords.append(user_keyword.strip())

    return list(dict.fromkeys(keywords))  # 중복 제거, 순서 유지


def classify_paper_dimensions(text: str) -> dict:
    """텍스트에서 교육공학 차원 분류 (간단한 키워드 매칭)"""
    text_lower = text.lower()
    result = {"topics": [], "methodologies": [], "populations": [], "frameworks": []}

    for category, terms in RESEARCH_TOPICS.items():
        for term in terms:
            if term.lower() in text_lower:
                if category not in result["topics"]:
                    result["topics"].append(category)
                break

    for category, terms in METHODOLOGIES.items():
        for term in terms:
            if term.lower() in text_lower:
                if category not in result["methodologies"]:
                    result["methodologies"].append(category)
                break

    for category, terms in TARGET_POPULATIONS.items():
        for term in terms:
            if term.lower() in text_lower:
                if category not in result["populations"]:
                    result["populations"].append(category)
                break

    for category, terms in THEORETICAL_FRAMEWORKS.items():
        for term in terms:
            if term.lower() in text_lower:
                if category not in result["frameworks"]:
                    result["frameworks"].append(category)
                break

    return result
