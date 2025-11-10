# 🎓 AI Learning Agent

> 개인 학습을 자동화하고 최적화하는 MCP 기반 AI 에이전트 시스템

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)

---

## 📋 프로젝트 비전

**문제**: 온라인 학습 자료는 넘쳐나지만, 양질의 자료를 찾고 → 체계적으로 정리하고 → 꾸준히 복습하는 것은 여전히 어렵다.

**해결**: AI 에이전트가 학습의 모든 단계를 자동화한다.
- 수동 검색 대신 → AI가 최적의 자료 찾기
- 메모장에 끄적이는 대신 → AI가 구조화된 노트 생성
- 복습 잊어버리는 대신 → AI가 최적 타이밍에 알림

---

## 🎯 핵심 기능

### 1. 🔍 지능형 학습 자료 큐레이션
YouTube에서 단순히 검색하는 게 아니라, **조회수, 평점, 최신성, 난이도**를 종합 분석해서 최적의 영상을 추천합니다.

### 2. 📝 자동 노트 생성
영상 자막을 추출해서 핵심만 요약하고, **Notion에 구조화된 학습 노트**를 자동 생성합니다.
- 주제별 카테고리
- 핵심 개념 정리
- 타임스탬프가 있는 영상 링크

### 3. 🔁 과학적 복습 관리
**에빙하우스 망각곡선** 이론을 적용해서 최적의 복습 타이밍을 계산하고 캘린더에 자동 등록합니다.
- 1차 복습: 1일 후 | 2차: 3일 후 | 3차: 7일 후 | 4차: 14일 후 | 5차: 30일 후

### 4. 🧠 의미 기반 검색
과거에 공부한 내용을 Vector DB에 저장해서, "비슷한 개념 공부한 적 있나요?" 같은 질문에 즉시 답변합니다.

### 5. ✏️ 맞춤 연습 문제 생성
학습한 내용을 바탕으로 난이도별 연습 문제를 자동 생성합니다.

---

## 🎬 사용자 시나리오

```
👤 사용자: "React Hooks 공부 시작해줘"

🤖 에이전트 동작 과정:

1️⃣ YouTube 검색
   ├─ "React Hooks tutorial 2024" 검색
   ├─ 30개 영상 발견
   └─ 조회수, 평점, 최신성 분석 → 상위 3개 선정

2️⃣ 콘텐츠 분석
   ├─ 각 영상의 자막 다운로드
   ├─ GPT로 내용 요약
   └─ 난이도 판단: "Intermediate"

3️⃣ Notion 노트 생성
   ├─ 페이지 제목: "📚 React Hooks"
   ├─ 추천 영상 3개 임베드
   ├─ 핵심 개념 정리 (useState, useEffect 등)
   └─ 학습 가이드 생성

4️⃣ 복습 일정 등록
   ├─ Google Calendar API 호출
   └─ 5개 복습 이벤트 생성 (1일, 3일, 7일, 14일, 30일 후)

5️⃣ Vector DB 저장
   ├─ 영상 자막 임베딩 생성
   └─ ChromaDB에 저장 (나중에 검색 가능)

✅ 완료 메시지:
"React Hooks 학습 계획이 준비되었습니다!
 3개 영상 (총 2시간 30분) 추천 완료
 복습 일정 5회 등록 완료
 Notion 페이지: [링크]"
```

---

## 🏗️ 시스템 아키텍처

### MCP 기반 구조

이 프로젝트는 **MCP (Model Context Protocol)**를 사용하여 AI 에이전트와 외부 서비스를 표준화된 방식으로 연결합니다.

```
┌─────────────┐         MCP Protocol        ┌─────────────┐
│             │◄──────────────────────────►│             │
│  AI Agent   │                            │  MCP Server │
│  (Python)   │                            │  (Node.js)  │
└─────────────┘                            └──────┬──────┘
                                                  │
                                          ┌───────▼────────┐
                                          │  External API  │
                                          │  (YouTube,     │
                                          │   Notion, etc) │
                                          └────────────────┘
```

**MCP의 장점**:
- 표준화된 인터페이스: 모든 도구가 동일한 방식으로 통신
- 플러그인 구조: 새 도구를 쉽게 추가/제거
- 재사용 가능: 한 번 만든 MCP 서버를 여러 AI 앱에서 사용

> 📖 상세한 아키텍처는 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) 참조
> 🔌 MCP Protocol 가이드는 [docs/MCP_GUIDE.md](docs/MCP_GUIDE.md) 참조

---

## 🛠️ 기술 스택

| 기술 | 역할 | 선택 이유 |
|------|------|----------|
| **OpenAI GPT-4o-mini** | AI 에이전트 두뇌 | Function Calling 지원, 비용 효율적 |
| **MCP Protocol** | 도구 통합 | 표준화된 인터페이스, 확장성 |
| **ChromaDB** | Vector DB | 로컬 작동, Python 네이티브 |
| **SQLite** | 학습 기록 저장 | 설치 불필요, 단일 파일 관리 |
| **Streamlit** | Web UI | Python만으로 UI 개발 가능 |
| **Notion API** | 노트 생성 | 강력한 문서 관리 기능 |
| **YouTube Data API** | 영상 검색 | 공식 API, 무료 |

---

## 🚀 빠른 시작

### 사전 요구사항

- **Python 3.11 이상**
- **Node.js 18 이상** (MCP 서버용)
- **OpenAI API 키** (필수)
- **Notion API 키** (필수)

### 1단계: 프로젝트 클론 및 환경 설정

```bash
# 프로젝트 클론
git clone https://github.com/your-username/learning-agent.git
cd learning-agent

# Python 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Python 패키지 설치
pip install -r requirements.txt

# Node.js MCP 서버 설치
npm install -g @modelcontextprotocol/server-youtube
npm install -g @modelcontextprotocol/server-notion
```

### 2단계: 환경 변수 설정

#### 방법 A: 자동 설정 (권장)

```bash
python scripts/setup_env.py
```

대화형으로 API 키를 입력하면 자동으로 `.env` 파일이 생성됩니다.

#### 방법 B: 수동 설정

```bash
# .env.example 복사
cp .env.example .env

# .env 파일 편집하여 API 키 입력
nano .env  # 또는 선호하는 에디터 사용
```

**필수 환경 변수**:
```bash
OPENAI_API_KEY=sk-proj-your-key-here
NOTION_API_KEY=secret_your-notion-key-here
NOTION_DATABASE_ID=your-database-id-here
```

> 📖 API 키 발급 방법은 [docs/API_SETUP.md](docs/API_SETUP.md) 참조

### 3단계: 환경 설정 검증

```bash
python config/settings.py
```

정상 설정되면 다음과 같이 표시됩니다:
```
============================================================
🎓 AI Learning Agent - 현재 설정
============================================================

🤖 OpenAI API:
  - API Key: sk-pr●●●●●●abc
  - Model: gpt-4o-mini
  ✅

📝 Notion API:
  - API Key: secr●●●●●●def
  - Database ID: abc1●●●●456
  ✅

✅ 환경 설정이 정상적으로 완료되었습니다!
```

### 4단계: 애플리케이션 실행

```bash
# Streamlit 웹 UI 실행
streamlit run src/ui/app.py

# 브라우저에서 자동으로 열림 (http://localhost:8501)
```

---

## 📁 프로젝트 구조

```
learning-agent/
│
├── 📄 README.md                    ← 지금 보고 있는 파일
├── 📄 requirements.txt             ← Python 패키지 목록
├── 📄 .env.example                 ← 환경변수 템플릿
├── 📄 .env                        ← 실제 API 키 (절대 커밋 금지!)
│
├── 📁 config/
│   ├── settings.py                ← 환경변수 관리
│   └── mcp_config.json            ← MCP 서버 설정
│
├── 📁 src/                        ← 메인 소스 코드
│   │
│   ├── 📁 agent/                  ← 🧠 AI 에이전트 핵심 로직
│   │   ├── core.py                   • LearningAgent 클래스
│   │   ├── tools.py                  • OpenAI Function 정의
│   │   └── utils.py                  • 헬퍼 함수들
│   │
│   ├── 📁 mcp/                    ← 🔌 MCP 클라이언트
│   │   ├── youtube_client.py         • YouTube 검색, 자막 추출
│   │   ├── notion_client.py          • Notion 페이지 CRUD
│   │   └── calendar_client.py        • Google Calendar 일정 관리
│   │
│   ├── 📁 storage/                ← 💾 데이터 저장소
│   │   ├── vector_store.py           • ChromaDB 래퍼
│   │   ├── database.py               • SQLite 래퍼
│   │   └── models.py                 • DB 스키마 정의
│   │
│   └── 📁 ui/                     ← 🖥️ Streamlit UI
│       └── app.py                    • 웹 애플리케이션
│
├── 📁 data/                       ← 📊 데이터 파일 (gitignore)
│   ├── chroma_db/                    • Vector DB
│   ├── learning.db                   • SQLite 데이터베이스
│   └── notes/                        • 백업 마크다운 파일
│
├── 📁 docs/                       ← 📚 상세 문서
│   ├── API_SETUP.md                  • API 키 발급 가이드
│   ├── MCP_GUIDE.md                  • MCP Protocol 완벽 가이드
│   ├── ARCHITECTURE.md               • 시스템 아키텍처 상세
│   ├── DEVELOPMENT.md                • 개발 가이드 (Phase별)
│   ├── CLAUDE_GUIDE.md               • Claude Code 활용법
│   └── TROUBLESHOOTING.md            • 문제 해결 가이드
│
├── 📁 scripts/                    ← 🛠️ 유틸리티 스크립트
│   ├── setup_env.py                  • 환경 설정 자동화
│   └── init_db.py                    • 데이터베이스 초기화
│
└── 📁 tests/                      ← 🧪 테스트 코드
    ├── test_agent.py
    ├── test_mcp.py
    └── test_storage.py
```

---

## 📍 현재 개발 상태

- [ ] **Phase 0**: 프로젝트 설정
  - [x] 프로젝트 구조 생성
  - [x] 환경 변수 관리 시스템
  - [x] 문서화
  - [ ] 의존성 설치 및 테스트

- [ ] **Phase 1**: 기초 인프라 구축 (예상: 2-3일)
  - [ ] SQLite 데이터베이스 스키마
  - [ ] ChromaDB 초기화
  - [ ] API 연결 테스트

- [ ] **Phase 2**: MCP 클라이언트 구현 (예상: 3-4일)
  - [ ] YouTube MCP Client
  - [ ] Notion MCP Client
  - [ ] Calendar MCP Client

- [ ] **Phase 3**: Function Calling 구현 (예상: 4-5일)
  - [ ] OpenAI Function 정의
  - [ ] LearningAgent 클래스
  - [ ] 에이전트 루프 로직

- [ ] **Phase 4**: Vector Store 구현 (예상: 2-3일)
  - [ ] 임베딩 생성 및 저장
  - [ ] 의미 기반 검색

- [ ] **Phase 5**: Streamlit UI 구현 (예상: 3-4일)
  - [ ] 대화 페이지
  - [ ] 학습 대시보드
  - [ ] 설정 페이지

**마지막 업데이트**: 2025-01-09
**다음 목표**: Phase 1 완료

> 📖 상세한 개발 가이드는 [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) 참조

---

## 💡 사용 예시

### CLI로 간단히 테스트 (Phase 3 이후)

```python
from src.agent.core import LearningAgent

agent = LearningAgent()
response = agent.run("React Hooks 공부 시작해줘")
print(response)
```

### Streamlit UI로 사용 (Phase 5 이후)

```bash
streamlit run src/ui/app.py
```

---

## 🔐 환경 변수 설정 가이드

### 필수 API 키

| API | 용도 | 발급 | 비용 |
|-----|------|------|------|
| **OpenAI** | GPT-4o-mini, Embedding | [platform.openai.com](https://platform.openai.com/api-keys) | $5 무료 크레딧 |
| **Notion** | 페이지 생성 | [notion.so/my-integrations](https://www.notion.so/my-integrations) | 무료 |

### 선택 API 키

| API | 용도 | 발급 | 비용 |
|-----|------|------|------|
| **YouTube** | 영상 검색 | [console.cloud.google.com](https://console.cloud.google.com) | 무료 |
| **Google Calendar** | 일정 관리 | [console.cloud.google.com](https://console.cloud.google.com) | 무료 |

> 📖 상세한 발급 방법은 [docs/API_SETUP.md](docs/API_SETUP.md) 참조

---

## 📚 문서

- **[API 설정 가이드](docs/API_SETUP.md)** - API 키 발급 단계별 안내
- **[MCP 가이드](docs/MCP_GUIDE.md)** - MCP Protocol 완벽 이해
- **[아키텍처](docs/ARCHITECTURE.md)** - 시스템 구조 상세
- **[개발 가이드](docs/DEVELOPMENT.md)** - Phase별 구현 방법
- **[Claude Code 활용](docs/CLAUDE_GUIDE.md)** - AI 협업 개발
- **[문제 해결](docs/TROUBLESHOOTING.md)** - 자주 발생하는 문제

---

## 💰 예상 비용

### 개발 단계 (월)
- OpenAI API: ~$5-10
- Notion: $0 (무료)
- YouTube: $0 (무료)
- **총 예상 비용: ~$5-10/월**

### 개인 사용 (월, 하루 5-10회 사용)
- OpenAI API: ~$2-5
- **총 예상 비용: ~$2-5/월**

---

## 🤝 기여

이 프로젝트는 개인 학습 프로젝트이지만, 기여를 환영합니다!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 라이센스

MIT License - 자유롭게 사용, 수정, 배포 가능합니다.

---

## 🆘 도움이 필요하신가요?

- **문제 해결**: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- **Issue 등록**: [GitHub Issues](https://github.com/your-username/learning-agent/issues)
- **MCP 공식 문서**: [modelcontextprotocol.io](https://modelcontextprotocol.io/)

---

## ✨ 다음 단계

1. **환경 설정 완료**:
   ```bash
   python scripts/setup_env.py
   python config/settings.py  # 검증
   ```

2. **개발 시작**:
   - [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) - Phase 1부터 단계별 진행

3. **Claude Code와 협업**:
   - [docs/CLAUDE_GUIDE.md](docs/CLAUDE_GUIDE.md) - AI와 함께 개발하는 법

---

**Happy Learning! 🚀**
