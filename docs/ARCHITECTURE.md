# 🏗️ 시스템 아키텍처

이 문서는 AI Learning Agent의 전체 시스템 구조와 각 구성 요소의 역할을 설명합니다.

## 📋 목차

- [전체 구조도](#전체-구조도)
- [계층별 역할](#계층별-역할)
- [데이터 플로우](#데이터-플로우)
- [에이전트 루프](#에이전트-루프)

---

## 전체 구조도

```
┌─────────────────────────────────────────────────────────────┐
│                    👤 사용자 인터페이스                       │
│                   Streamlit Web Application                  │
│                                                              │
│  [대화 페이지]  [학습 대시보드]  [설정]                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP/WebSocket
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  🤖 AI 에이전트 코어                          │
│              LearningAgent (Python Class)                    │
│                                                              │
│  ┌────────────────────────────────────────────────┐         │
│  │  OpenAI GPT-4o-mini + Function Calling        │         │
│  │                                                │         │
│  │  핵심 로직:                                     │         │
│  │  1. 사용자 의도 파악                            │         │
│  │  2. 필요한 도구(Function) 선택                  │         │
│  │  3. 도구 실행 및 결과 수집                      │         │
│  │  4. 결과 분석 → 다음 액션 결정                  │         │
│  │  5. 최종 응답 생성                             │         │
│  │                                                │         │
│  │  (루프를 돌며 복잡한 작업을 단계별로 수행)       │         │
│  └────────────────────────────────────────────────┘         │
└─────┬────────┬────────┬──────────┬────────────────────┘
      │        │        │          │
      │        │        │          │
┌─────▼──┐ ┌──▼────┐ ┌─▼──────┐ ┌▼─────────────┐
│  MCP   │ │Vector│ │SQLite  │ │  OpenAI      │
│Servers │ │  DB  │ │Database│ │  Embedding   │
│        │ │      │ │        │ │  API         │
└─┬──┬──┘ │Chroma│ │학습기록│ └──────────────┘
  │  │    └──────┘ └────────┘
  │  │
  │  └──────────┐
  │             │
┌─▼──────┐ ┌───▼────┐ ┌──────────┐
│YouTube │ │ Notion │ │ Calendar │
│  API   │ │  API   │ │   API    │
└────────┘ └────────┘ └──────────┘
```

---

## 계층별 역할

### 1️⃣ 사용자 인터페이스 계층 (Streamlit)

**역할**: 사용자와의 접점

**기술**: Streamlit (Python 웹 프레임워크)

**페이지 구성**:
- **대화 페이지**: ChatGPT 스타일 인터페이스
- **학습 대시보드**: 진행 상황 시각화
- **설정**: API 키, 선호도 관리

**파일**: `src/ui/app.py`

---

### 2️⃣ AI 에이전트 계층 (핵심 두뇌)

**역할**: 의사결정 및 작업 오케스트레이션

**기술**: OpenAI GPT-4o-mini Function Calling

**특징**:
- 사용자 요청을 이해하고 필요한 작업 분해
- 여러 도구를 조합해서 복잡한 작업 수행
- 각 단계의 결과를 분석하고 다음 행동 결정

**핵심 클래스**: `LearningAgent`

**주요 메서드**:
```python
class LearningAgent:
    def run(self, user_message: str) -> str:
        """
        사용자 메시지를 받아서 처리하고 최종 응답 반환

        Flow:
        1. 대화 히스토리에 메시지 추가
        2. OpenAI API 호출 (messages + tools)
        3. Tool call 있으면 실행 → 결과를 다시 OpenAI에 전달 (루프)
        4. Tool call 없으면 최종 응답 반환
        """

    def _execute_function(self, name: str, arguments: dict) -> Any:
        """
        Function 실행 라우터

        name에 따라 적절한 MCP Client 호출
        """
```

**파일**: `src/agent/core.py`

---

### 3️⃣ 도구 계층 (MCP Servers)

**역할**: 외부 서비스와의 통신

**기술**: Model Context Protocol (표준화된 도구 인터페이스)

**구성**:

| MCP Server | 역할 | 주요 기능 |
|-----------|------|----------|
| **YouTube MCP** | 영상 검색, 자막 추출 | `search()`, `get_transcript()` |
| **Notion MCP** | 페이지 생성, 수정 | `create_page()`, `update_page()` |
| **Calendar MCP** | 일정 등록, 조회 | `create_event()`, `list_events()` |

**Python Client 파일**:
- `src/mcp/youtube_client.py`
- `src/mcp/notion_client.py`
- `src/mcp/calendar_client.py`

**통신 방식**:
- JSON-RPC 2.0 over stdio
- MCP 서버는 Node.js 프로세스로 실행
- Python에서 subprocess로 관리

---

### 4️⃣ 저장소 계층

#### Vector DB (ChromaDB)

**역할**: 학습 내용의 의미 기반 검색

**기능**:
- 임베딩 벡터 저장
- 유사도 검색 (코사인 유사도)
- 메타데이터 필터링

**파일**: `src/storage/vector_store.py`

**데이터 구조**:
```python
{
    "id": "video_abc123_chunk_1",
    "embedding": [0.1, 0.2, ...],  # 1536 차원
    "metadata": {
        "video_id": "abc123",
        "topic": "React Hooks",
        "timestamp": "2024-01-15",
        "chunk_index": 1
    },
    "document": "React Hooks는 함수형 컴포넌트에서..."
}
```

#### SQLite Database

**역할**: 구조화된 데이터 저장

**테이블 구조**:

**learning_records** (학습 기록)
```sql
CREATE TABLE learning_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    notion_page_url TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    difficulty TEXT CHECK(difficulty IN ('Beginner', 'Intermediate', 'Advanced'))
);
```

**video_records** (추천 영상 목록)
```sql
CREATE TABLE video_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    learning_record_id INTEGER,
    video_id TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    views INTEGER,
    rating REAL,
    duration TEXT,
    FOREIGN KEY (learning_record_id) REFERENCES learning_records(id)
);
```

**review_schedules** (복습 일정)
```sql
CREATE TABLE review_schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    learning_record_id INTEGER,
    review_date DATE NOT NULL,
    completed BOOLEAN DEFAULT FALSE,
    completed_at DATETIME,
    FOREIGN KEY (learning_record_id) REFERENCES learning_records(id)
);
```

**파일**: `src/storage/database.py`, `src/storage/models.py`

---

## 데이터 플로우

### 시나리오: "React 공부 시작해줘"

```
[1단계] 사용자 입력
────────────────────
사용자: "React 공부 시작해줘"
    │
    ▼
Streamlit → LearningAgent.run()


[2단계] 에이전트 의도 파악
────────────────────────
LearningAgent → OpenAI API
    │
    │  Messages: [
    │    {role: "system", content: "당신은 학습 도우미..."},
    │    {role: "user", content: "React 공부 시작해줘"}
    │  ]
    │  Tools: [search_youtube_videos, create_notion_page, ...]
    │
    ▼
OpenAI 응답:
    {
      tool_calls: [{
        function: "search_youtube_videos",
        arguments: {
          query: "React tutorial 2024 beginner",
          max_results: 5
        }
      }]
    }


[3단계] Function 실행
───────────────────
LearningAgent._execute_function()
    │
    ▼
YouTubeMCPClient.search()
    │
    │  MCP Protocol (JSON-RPC)
    │
    ▼
YouTube MCP Server → YouTube Data API
    │
    ▼
결과: [5개 영상 정보]


[4단계] 결과를 다시 OpenAI에 전달
──────────────────────────────
Messages: [
  ... (이전 대화),
  {
    role: "tool",
    tool_call_id: "call_123",
    name: "search_youtube_videos",
    content: "[5개 영상 JSON]"
  }
]
    │
    ▼
OpenAI가 결과 분석 후 다음 액션:
    {
      tool_calls: [{
        function: "get_video_transcript",
        arguments: {video_id: "abc123"}
      }]
    }


[5-7단계] 반복
─────────────
자막 추출 → Notion 페이지 생성 → 복습 일정 등록 → Vector DB 저장


[8단계] 최종 응답
────────────────
OpenAI가 tool_calls 없이 텍스트 응답:
    {
      content: "React 학습 계획이 완료되었습니다!
                ✅ 3개 영상 추천
                ✅ Notion 학습 노트 생성
                ✅ 복습 일정 5회 등록"
    }
    │
    ▼
Streamlit UI에 표시
```

---

## 에이전트 루프

```
┌──────────────────┐
│  사용자 입력 수신  │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────┐
│ OpenAI API 호출           │
│ (messages + tools)        │
└────────┬─────────────────┘
         │
         ▼
    ┌────────────┐
    │ Tool Call? │
    └──┬─────┬───┘
       │     │
    Yes│     │No
       │     │
       ▼     ▼
┌────────┐  ┌──────────────┐
│Function│  │ 최종 응답     │
│실행     │  │ → 사용자에게 │
└───┬────┘  └──────────────┘
    │
    │ 결과
    │
    ▼
┌──────────────┐
│ 결과를 다시   │
│ OpenAI에 전달│
└──────┬───────┘
       │
       │ (루프)
       └──────► (다시 OpenAI API 호출)

※ 최대 10번 반복 (무한 루프 방지)
```

### 루프 흐름 코드 예시

```python
def run(self, user_message: str) -> str:
    self.messages.append({"role": "user", "content": user_message})

    for iteration in range(MAX_ITERATIONS):
        # OpenAI API 호출
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=self.messages,
            tools=self.tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        # Tool call이 없으면 최종 응답
        if not message.tool_calls:
            return message.content

        # Tool call 실행
        self.messages.append(message)
        for tool_call in message.tool_calls:
            result = self._execute_function(
                tool_call.function.name,
                json.loads(tool_call.function.arguments)
            )

            self.messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # 다음 iteration으로 (루프 계속)

    return "최대 반복 횟수에 도달했습니다."
```

---

## 기술 스택 선택 이유

| 기술 | 선택 이유 | 대안과의 비교 |
|------|----------|--------------|
| **OpenAI GPT-4o-mini** | • 강력한 Function Calling 지원<br>• 복잡한 추론 능력<br>• 비용 효율적 ($0.15/1M tokens)<br>• 한국어 우수 | Llama 3.2: 로컬 가능하지만 추론 능력 부족<br>Claude: 비용 높음 |
| **MCP Protocol** | • 표준화된 도구 인터페이스<br>• 다양한 서비스 쉽게 연결<br>• 확장성 좋음 | LangChain Tools: 더 무겁고 복잡함<br>직접 API 호출: 관리 어려움 |
| **ChromaDB** | • 로컬에서 작동 (비용 $0)<br>• Python 네이티브<br>• 간단한 API | Pinecone: 유료, 클라우드 의존<br>Weaviate: 오버킬 (너무 복잡) |
| **Streamlit** | • Python만으로 UI 개발<br>• 빠른 프로토타이핑<br>• 자동 리로드 | React: 프론트엔드 지식 필요<br>Flask: UI 직접 구현 필요 |
| **SQLite** | • 설치 불필요<br>• 단일 파일로 관리 쉬움<br>• 개인 프로젝트에 충분 | PostgreSQL: 오버킬<br>MySQL: 설치 및 관리 부담 |

---

## 참고 자료

- [MCP 가이드](MCP_GUIDE.md) - MCP Protocol 상세 설명
- [개발 가이드](DEVELOPMENT.md) - 구현 방법
- [OpenAI Function Calling 문서](https://platform.openai.com/docs/guides/function-calling)
