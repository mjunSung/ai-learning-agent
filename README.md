# 🎓 AI Learning Agent

> **MCP 기반 AI 학습 비서 - 자동으로 학습하고, 정리하고, 복습하세요!**

AI Learning Agent는 OpenAI GPT와 MCP(Model Context Protocol)를 활용한 지능형 학습 자동화 시스템입니다. YouTube에서 최적의 학습 자료를 찾고, 자막을 분석하며, Notion에 구조화된 노트를 자동으로 생성하고, 과학적 복습 일정까지 관리해줍니다.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-green.svg)](https://openai.com/)
[![MCP](https://img.shields.io/badge/MCP-Protocol-orange.svg)](https://modelcontextprotocol.io/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red.svg)](https://streamlit.io/)

---

## ✨ 주요 기능

### 🤖 AI 기반 자동 학습
- **YouTube 검색**: 주제에 맞는 최고의 교육 영상 자동 검색
- **자막 분석**: 영상 자막을 추출하고 핵심 내용 파악
- **노트 자동 생성**: Notion에 구조화된 학습 노트 작성
- **의미 검색**: ChromaDB로 학습 내용 의미 기반 검색

### 📅 과학적 복습 관리
- **Ebbinghaus 망각곡선**: 1, 3, 7, 14, 30일 간격 복습
- **자동 알림**: 복습 일정 자동 생성 및 추적
- **AI 복습 문제**: 학습 내용 기반 문제 자동 생성
- **진도 추적**: 복습 완료율 및 학습 통계

### 🎨 직관적인 Web UI
- **대화형 챗봇**: AI와 자연어로 대화하며 학습
- **학습 대시보드**: 실시간 학습 진행 상황 확인
- **통계 시각화**: Plotly 기반 학습 데이터 분석
- **모바일 지원**: 반응형 디자인

---

## 🚀 빠른 시작 (5분)

### 1️⃣ 설치

```bash
# 저장소 클론
git clone <repository-url>
cd learning_agent

# Python 패키지 설치
pip install -r requirements.txt

# Node.js 패키지 설치 (MCP 서버)
npm install -g @notionhq/notion-mcp-server
npm install -g @kimtaeyoon83/mcp-server-youtube-transcript
```

### 2️⃣ 환경 설정

```bash
# .env 파일 생성
cp .env.example .env
```

`.env` 파일을 열어 API 키를 입력하세요:

```env
# OpenAI API (필수)
OPENAI_API_KEY=sk-proj-your-openai-key-here

# Notion API (필수)
NOTION_API_KEY=secret_your-notion-key-here
NOTION_PARENT_PAGE_ID=your-page-id-here

# YouTube API (필수)
YOUTUBE_API_KEY=your-youtube-key-here
```

<details>
<summary>📋 API 키 발급 방법</summary>

#### OpenAI API
1. https://platform.openai.com/api-keys 접속
2. "Create new secret key" 클릭
3. 생성된 키 복사 (sk-proj-로 시작)

#### Notion API
1. https://www.notion.so/my-integrations 접속
2. "New integration" 클릭
3. Integration token 복사 (secret_로 시작)
4. 학습 노트를 저장할 페이지에 Integration 연결

#### YouTube Data API
1. https://console.cloud.google.com/ 접속
2. 프로젝트 생성 후 "YouTube Data API v3" 활성화
3. "API 및 서비스" > "사용자 인증 정보" > "API 키 만들기"

자세한 내용: [docs/API_SETUP.md](docs/API_SETUP.md)

</details>

### 3️⃣ 데이터베이스 초기화

```bash
python scripts/init_db.py
```

### 4️⃣ API 연결 확인

```bash
python scripts/test_api.py
```

예상 출력:
```
✅ OpenAI API 테스트 성공!
✅ Notion API 테스트 성공!
✅ YouTube API 테스트 성공!
🎉 모든 필수 API 테스트를 통과했습니다!
```

### 5️⃣ 앱 실행

```bash
streamlit run src/ui/app.py
```

브라우저가 자동으로 열리며 http://localhost:8501 로 이동합니다.

---

## 📖 사용 방법

### 🎯 방법 1: Web UI (추천)

```bash
streamlit run src/ui/app.py
```

#### 학습 세션 시작하기
1. 좌측 사이드바에서 "Start Agent" 클릭
2. "📚 Learning Session" 페이지로 이동
3. 학습하고 싶은 주제 입력 (예: "Python decorators")
4. 난이도 선택 (Beginner/Intermediate/Advanced)
5. "🎓 Start Learning" 클릭

**AI가 자동으로 수행:**
- ✅ YouTube에서 관련 영상 검색 (조회수/평점 기준)
- ✅ 최적의 영상 선택 및 자막 추출
- ✅ GPT로 내용 분석 및 요약
- ✅ Notion에 구조화된 노트 생성
  - 개요 (Overview)
  - 핵심 개념 (Key Concepts)
  - 상세 설명 (Detailed Explanation)
  - 실습 권장사항 (Practice Recommendations)
- ✅ ChromaDB에 임베딩 저장
- ✅ 5회 복습 일정 자동 생성 (1, 3, 7, 14, 30일 후)

#### 복습하기
1. "📝 Review Dashboard" 페이지로 이동
2. 오늘 예정된 복습 항목 확인
3. "🎯 Start Review" 클릭
4. AI가 생성한 복습 문제 풀기
5. 메모 작성 후 "✅ Mark Complete"

#### 통계 보기
1. "📊 Statistics" 페이지로 이동
2. 학습 활동 타임라인, 난이도별 분포 확인
3. 복습 완료율 그래프 보기
4. CSV로 데이터 내보내기

---

### 🐍 방법 2: Python API

#### 전체 학습 워크플로우 실행

```python
from src.agent.workflows import LearningWorkflow

# 워크플로우 생성
workflow = LearningWorkflow()

# 새로운 주제 학습
result = workflow.learn_topic(
    topic="React Hooks",
    difficulty="Intermediate",
    language="ko"
)

print(f"학습 완료! Record ID: {result['learning_record_id']}")
print(f"완료된 단계: {result['steps_completed']}")
print(f"다음 복습: {result['review_dates'][0]}")
```

#### 대화형 AI Agent 사용

```python
from src.agent.core import LearningAgent

with LearningAgent() as agent:
    # YouTube 검색
    response = agent.chat("Python async 튜토리얼을 YouTube에서 찾아서 상위 3개 보여줘")
    print(response)

    # Notion에 노트 생성
    response = agent.chat("Python의 async/await에 대한 학습 노트를 만들어줘")
    print(response)

    # 복습 문제 생성
    response = agent.chat("Python 데코레이터에 대한 복습 문제 3개 만들어줘")
    print(response)
```

#### 복습 관리

```python
from src.agent.workflows import LearningWorkflow

workflow = LearningWorkflow()

# 오늘 복습할 항목 조회
today_reviews = workflow.get_today_reviews()
print(f"오늘 {len(today_reviews)}개 복습 예정")

for review in today_reviews:
    print(f"- {review['topic']} (Review #{review['review_number']})")

# 특정 주제 복습
review_content = workflow.review_topic(learning_record_id=1)
print(review_content)
```

---

### 💻 방법 3: CLI 스크립트

#### MCP 연결 테스트
```bash
python scripts/test_mcp.py
```

#### Agent 기능 테스트
```bash
python scripts/test_agent.py
```

#### 데이터베이스 직접 조회
```python
from src.storage.database import get_db_manager

db = get_db_manager()

# 최근 학습 기록 조회
records = db.get_all_learning_records(limit=10)
for record in records:
    print(f"{record.topic} - {record.difficulty}")

# 통계 조회
stats = db.get_learning_stats(days=30)
print(f"학습 기록: {stats['total_learning_records']}")
print(f"완료된 복습: {stats['completed_reviews']}")
```

---

## 🏗️ 프로젝트 구조

```
learning_agent/
├── src/
│   ├── agent/              # AI Agent 코어
│   │   ├── core.py         # LearningAgent (OpenAI Function Calling)
│   │   └── workflows.py    # LearningWorkflow (자동화 워크플로우)
│   │
│   ├── mcp/                # MCP 클라이언트
│   │   ├── youtube_client.py   # YouTube 자막 추출
│   │   ├── notion_client.py    # Notion 페이지 생성/검색
│   │   └── manager.py          # 통합 관리자
│   │
│   ├── storage/            # 데이터 저장
│   │   ├── database.py     # SQLite (학습 기록, 영상, 복습)
│   │   ├── vector_store.py # ChromaDB (의미 검색)
│   │   └── models.py       # SQLAlchemy 모델
│   │
│   └── ui/                 # Streamlit Web UI
│       ├── app.py          # 메인 앱
│       └── pages/
│           ├── 1_learning_session.py   # 학습 세션
│           ├── 2_review_dashboard.py   # 복습 대시보드
│           └── 3_statistics.py         # 통계 시각화
│
├── scripts/                # 유틸리티 스크립트
│   ├── init_db.py          # 데이터베이스 초기화
│   ├── test_api.py         # API 연결 테스트
│   ├── test_mcp.py         # MCP 서버 테스트
│   └── test_agent.py       # Agent 기능 테스트
│
├── config/
│   └── settings.py         # 환경 설정 관리
│
├── docs/                   # 문서
│   ├── API_SETUP.md        # API 키 발급 가이드
│   ├── ARCHITECTURE.md     # 시스템 아키텍처
│   ├── MCP_GUIDE.md        # MCP 프로토콜 설명
│   └── TROUBLESHOOTING.md  # 문제 해결
│
├── data/                   # 데이터 파일
│   ├── learning.db         # SQLite 데이터베이스
│   └── chroma_db/          # ChromaDB 벡터 저장소
│
├── .env                    # 환경 변수 (비공개)
├── .env.example            # 환경 변수 템플릿
├── requirements.txt        # Python 패키지
├── DESIGN.md               # 설계 문서
└── README.md               # 이 파일
```

---

## 🛠️ 기술 스택

### 핵심 기술
- **Python 3.10+**: 메인 프로그래밍 언어
- **OpenAI GPT-4o-mini**: AI 추론 및 Function Calling
- **MCP Protocol**: 외부 서비스 통합 표준

### 저장소 & 데이터베이스
- **SQLite + SQLAlchemy**: 학습 기록 관계형 저장
- **ChromaDB**: 벡터 임베딩 및 의미 검색
- **OpenAI Embeddings**: text-embedding-3-small

### 외부 API
- **YouTube Data API v3**: 영상 검색 및 메타데이터
- **Notion API**: 노트 생성 및 관리
- **MCP Servers**:
  - `@notionhq/notion-mcp-server`: Notion 통합
  - `@kimtaeyoon83/mcp-server-youtube-transcript`: 자막 추출

### 프론트엔드 & 시각화
- **Streamlit**: Web UI 프레임워크
- **Plotly**: 인터랙티브 차트
- **Pandas**: 데이터 처리

---

## 📊 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                      Streamlit Web UI                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   홈     │  │  학습    │  │  복습    │  │  통계    │   │
│  │대시보드   │  │  세션    │  │대시보드   │  │          │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI Agent Layer                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  LearningAgent (OpenAI Function Calling)             │   │
│  │  - 다중 턴 대화                                       │   │
│  │  - 자동 도구 선택                                     │   │
│  │  - 컨텍스트 관리                                      │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  LearningWorkflow (오케스트레이션)                    │   │
│  │  - 엔드투엔드 학습 자동화                              │   │
│  │  - 복습 스케줄링                                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    MCP Layer (Tools)                        │
│  ┌────────────┐  ┌────────────┐  ┌────────────────────┐   │
│  │  YouTube   │  │   Notion   │  │  YouTube Search    │   │
│  │   Client   │  │   Client   │  │  (Google API)      │   │
│  │            │  │            │  │                    │   │
│  │ - 자막     │  │ - 페이지   │  │ - 영상 검색        │   │
│  │   추출     │  │   생성     │  │ - 메타데이터       │   │
│  └────────────┘  │ - 검색     │  └────────────────────┘   │
│                  │ - 추가     │                            │
│                  └────────────┘                            │
└─────────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Storage Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐  │
│  │   SQLite     │  │   ChromaDB   │  │   Notion API    │  │
│  │              │  │              │  │                 │  │
│  │ - 학습기록    │  │ - 임베딩     │  │ - 원격 노트     │  │
│  │ - 영상       │  │ - 의미검색    │  │ - 협업         │  │
│  │ - 복습       │  │              │  │                 │  │
│  └──────────────┘  └──────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 고급 설정

### 환경 변수 상세

```env
# OpenAI 설정
OPENAI_API_KEY=sk-proj-xxx
OPENAI_MODEL=gpt-4o-mini              # 사용할 모델
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# Notion 설정
NOTION_API_KEY=secret_xxx
NOTION_PARENT_PAGE_ID=xxx             # 노트가 생성될 페이지 ID
NOTION_DATABASE_ID=xxx                # (선택) 데이터베이스 ID

# YouTube 설정
YOUTUBE_API_KEY=xxx

# 데이터베이스 경로
SQLITE_DB_PATH=./data/learning.db
CHROMA_PERSIST_DIRECTORY=./data/chroma_db

# 복습 간격 (일)
REVIEW_INTERVALS=1,3,7,14,30

# 로그 설정
LOG_LEVEL=INFO
LOG_FILE_PATH=./logs/app.log
```

### 커스터마이징

#### 1. 복습 간격 변경
```python
# config/settings.py
REVIEW_INTERVALS = [1, 2, 4, 8, 16, 32]  # 2의 거듭제곱
```

#### 2. AI 모델 변경
```env
# .env
OPENAI_MODEL=gpt-4-turbo  # 더 강력한 모델
```

#### 3. 시스템 프롬프트 수정
```python
# src/agent/core.py - _get_system_prompt() 메서드 수정
```

---

## 🐛 문제 해결

### API 연결 오류
```bash
# API 키 확인
python scripts/test_api.py

# .env 파일 확인
cat .env
```

### MCP 서버 오류
```bash
# MCP 서버 재설치
npm install -g @notionhq/notion-mcp-server
npm install -g @kimtaeyoon83/mcp-server-youtube-transcript

# MCP 테스트
python scripts/test_mcp.py
```

### 데이터베이스 초기화
```bash
# 데이터베이스 삭제 후 재생성
rm -rf data/
python scripts/init_db.py
```

### Streamlit 포트 변경
```bash
streamlit run src/ui/app.py --server.port 8502
```

더 많은 문제 해결 방법: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

---

## 📚 문서

- **[DESIGN.md](DESIGN.md)**: 전체 시스템 설계 및 아키텍처
- **[docs/API_SETUP.md](docs/API_SETUP.md)**: API 키 발급 상세 가이드
- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**: 기술 아키텍처 심층 분석
- **[docs/MCP_GUIDE.md](docs/MCP_GUIDE.md)**: MCP 프로토콜 설명
- **[docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)**: 문제 해결 가이드

---

## 📝 라이선스

이 프로젝트는 개인 학습 목적으로 제작되었습니다.

---

## 🙏 감사의 말

- **OpenAI**: GPT-4o-mini 및 Embeddings API
- **Anthropic**: Model Context Protocol (MCP) 표준
- **Notion**: 강력한 노트 API
- **Google**: YouTube Data API
- **Streamlit**: 훌륭한 Web UI 프레임워크

---

<div align="center">

**Made with ❤️ using AI and MCP**

[시작하기](#-빠른-시작-5분) • [문서](docs/) • [설계](DESIGN.md)

</div>
