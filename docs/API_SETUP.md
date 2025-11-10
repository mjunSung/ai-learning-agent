# 🔐 API 키 발급 완벽 가이드

이 문서에서는 AI Learning Agent를 사용하기 위해 필요한 모든 API 키를 발급받는 방법을 단계별로 안내합니다.

## 📋 목차

- [필수 API](#필수-api)
  - [1. OpenAI API](#1-openai-api)
  - [2. Notion API](#2-notion-api)
- [선택 API](#선택-api)
  - [3. YouTube Data API](#3-youtube-data-api-선택)
  - [4. Google Calendar API](#4-google-calendar-api-선택)
- [환경 변수 설정](#환경-변수-설정)

---

## 필수 API

### 1. OpenAI API

AI 에이전트의 두뇌(GPT-4o-mini) 및 임베딩 생성에 사용됩니다.

#### 💰 비용 정보
- **GPT-4o-mini**: $0.150/1M input tokens, $0.600/1M output tokens
- **text-embedding-3-small**: $0.020/1M tokens
- **신규 가입 혜택**: $5 무료 크레딧 제공
- **예상 월 비용**: 개인 사용 기준 $2-10 (하루 5-10회 사용)

#### 📝 발급 단계

**Step 1: OpenAI 계정 생성**
1. https://platform.openai.com 접속
2. "Sign up" 클릭하여 계정 생성
3. 이메일 인증 완료

**Step 2: API 키 생성**
1. 로그인 후 https://platform.openai.com/api-keys 접속
2. 왼쪽 메뉴에서 "API keys" 클릭
3. "Create new secret key" 버튼 클릭
4. 키 이름 입력 (예: "Learning Agent")
5. **중요**: API 키가 한 번만 표시되므로 즉시 복사
   ```
   sk-proj-abc123def456...
   ```

**Step 3: 비용 제한 설정 (권장)**
1. https://platform.openai.com/account/limits 접속
2. "Usage limits" 섹션에서 월 예산 설정
3. 권장: $10-20 (초과 시 자동 중단)

**Step 4: .env 파일에 추가**
```bash
OPENAI_API_KEY=sk-proj-your-actual-key-here
```

#### ✅ 검증
```python
# 터미널에서 실행
python -c "
from openai import OpenAI
import os
client = OpenAI(api_key='sk-proj-your-key-here')
response = client.chat.completions.create(
    model='gpt-4o-mini',
    messages=[{'role': 'user', 'content': 'Hello!'}]
)
print('✅ OpenAI API 연결 성공!')
print(response.choices[0].message.content)
"
```

---

### 2. Notion API

학습 노트를 Notion 페이지로 저장하는 데 사용됩니다.

#### 💰 비용 정보
- **완전 무료**

#### 📝 발급 단계

**Step 1: Notion Integration 생성**
1. https://www.notion.so/my-integrations 접속
2. "+ New integration" 버튼 클릭
3. 기본 정보 입력:
   - **Name**: Learning Agent
   - **Logo**: (선택사항)
   - **Associated workspace**: 본인의 워크스페이스 선택
4. **Capabilities** 설정 (권한 선택):
   - ✅ **Read content** (페이지 읽기)
   - ✅ **Insert content** (페이지 생성)
   - ✅ **Update content** (페이지 수정)
   - ❌ Delete content (불필요)
5. "Submit" 클릭
6. **Internal Integration Token** 복사
   ```
   secret_abc123def456...
   ```

**Step 2: Notion 데이터베이스 생성**
1. Notion 앱 또는 웹에서 새 페이지 생성
2. 페이지 이름: "📚 학습 노트" (또는 원하는 이름)
3. `/database` 타이핑하여 "Table - Full page" 선택
4. 데이터베이스 속성 설정:
   - **Name** (Title) - 기본 제공
   - **Topic** (Text) - 추가
   - **Difficulty** (Select: Beginner, Intermediate, Advanced) - 추가
   - **Created** (Created time) - 추가
   - **Tags** (Multi-select) - 추가

**Step 3: Integration 연결**
1. 생성한 데이터베이스 페이지 열기
2. 우측 상단 "•••" (더보기) 클릭
3. "Connections" 또는 "+ Add connections" 클릭
4. 방금 생성한 "Learning Agent" Integration 선택
5. "Confirm" 클릭

**Step 4: Database ID 가져오기**
1. 데이터베이스 페이지의 URL 확인:
   ```
   https://www.notion.so/workspace-name/abc123def456?v=xyz...
   ```
2. `abc123def456` 부분이 Database ID
3. 32자 영숫자 문자열 복사

**Step 5: .env 파일에 추가**
```bash
NOTION_API_KEY=secret_your-actual-key-here
NOTION_DATABASE_ID=your-actual-database-id-here
```

#### ✅ 검증
```python
# 터미널에서 실행
python -c "
from notion_client import Client
notion = Client(auth='secret_your-key-here')

# Database 정보 조회
db = notion.databases.retrieve(database_id='your-database-id')
print('✅ Notion API 연결 성공!')
print(f'Database 이름: {db[\"title\"][0][\"plain_text\"]}')
"
```

---

## 선택 API

### 3. YouTube Data API (선택)

YouTube 영상 검색 및 메타데이터 조회에 사용됩니다.

> **참고**: MCP 서버가 자체적으로 YouTube 검색을 처리할 수 있으므로 선택사항입니다. MCP 서버 구현에 따라 API 키가 필요할 수도, 불필요할 수도 있습니다.

#### 💰 비용 정보
- **완전 무료**
- 일일 quota: 10,000 units (일반 사용자에게 충분)

#### 📝 발급 단계

**Step 1: Google Cloud Project 생성**
1. https://console.cloud.google.com 접속
2. Google 계정으로 로그인
3. 프로젝트 선택 드롭다운 클릭 → "New Project"
4. 프로젝트 이름: "Learning Agent" 입력
5. "Create" 클릭

**Step 2: YouTube Data API 활성화**
1. 좌측 메뉴에서 "APIs & Services" → "Library" 클릭
2. 검색창에 "YouTube Data API v3" 검색
3. "YouTube Data API v3" 클릭
4. "Enable" 버튼 클릭

**Step 3: API 키 생성**
1. 좌측 메뉴에서 "APIs & Services" → "Credentials" 클릭
2. 상단 "+ CREATE CREDENTIALS" 클릭
3. "API key" 선택
4. API 키가 생성되면 복사
   ```
   AIzaSyAbc123Def456...
   ```

**Step 4: API 키 제한 설정 (권장)**
1. 생성된 API 키 옆의 "Edit" (연필 아이콘) 클릭
2. "API restrictions" 섹션:
   - "Restrict key" 선택
   - "YouTube Data API v3"만 체크
3. "Save" 클릭

**Step 5: .env 파일에 추가**
```bash
YOUTUBE_API_KEY=AIzaSyA-your-actual-key-here
```

#### ✅ 검증
```bash
# curl로 간단히 테스트
curl "https://www.googleapis.com/youtube/v3/search?part=snippet&q=python+tutorial&key=YOUR_API_KEY"
```

---

### 4. Google Calendar API (선택)

복습 일정을 Google Calendar에 자동 등록하는 데 사용됩니다.

#### 💰 비용 정보
- **완전 무료**

#### 📝 발급 단계

**Step 1: Google Cloud Project 사용**
- YouTube API에서 생성한 프로젝트 재사용 가능

**Step 2: Google Calendar API 활성화**
1. https://console.cloud.google.com 접속
2. "APIs & Services" → "Library"
3. "Google Calendar API" 검색
4. "Enable" 클릭

**Step 3: OAuth 2.0 Credentials 생성**
1. "APIs & Services" → "Credentials"
2. "+ CREATE CREDENTIALS" → "OAuth client ID"
3. "Configure Consent Screen" (처음인 경우):
   - User Type: "External" 선택
   - App name: "Learning Agent"
   - User support email: 본인 이메일
   - Developer contact: 본인 이메일
   - "Save and Continue" 클릭
   - Scopes: 건너뛰기
   - Test users: 본인 이메일 추가
   - "Save and Continue"

4. "Create OAuth client ID":
   - Application type: "Desktop app"
   - Name: "Learning Agent Desktop"
   - "Create" 클릭

5. **credentials.json 다운로드**:
   - "Download JSON" 버튼 클릭
   - 파일을 프로젝트 루트에 `credentials.json`으로 저장

**Step 4: .env 파일에 추가**
```bash
GOOGLE_CALENDAR_CREDENTIALS_PATH=./credentials.json
```

#### ✅ 검증
```python
# 처음 실행 시 브라우저에서 권한 승인 필요
python -c "
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar']

flow = InstalledAppFlow.from_client_secrets_file(
    'credentials.json', SCOPES)
creds = flow.run_local_server(port=0)

service = build('calendar', 'v3', credentials=creds)
calendar_list = service.calendarList().list().execute()
print('✅ Google Calendar API 연결 성공!')
print(f'사용 가능한 캘린더: {len(calendar_list[\"items\"])}개')
"
```

---

## 환경 변수 설정

### 방법 1: 자동 설정 스크립트 사용 (권장)

```bash
python scripts/setup_env.py
```

대화형으로 API 키를 입력하면 자동으로 `.env` 파일이 생성됩니다.

### 방법 2: 수동 설정

**Step 1: .env 파일 생성**
```bash
cp .env.example .env
```

**Step 2: .env 파일 편집**
```bash
# 선호하는 에디터로 열기
nano .env
# 또는
code .env
# 또는
vim .env
```

**Step 3: API 키 입력**

위에서 발급받은 키들을 각 항목에 입력:

```bash
# 필수
OPENAI_API_KEY=sk-proj-abc123...
NOTION_API_KEY=secret_abc123...
NOTION_DATABASE_ID=abc123def456...

# 선택
YOUTUBE_API_KEY=AIzaSyAbc123...
GOOGLE_CALENDAR_CREDENTIALS_PATH=./credentials.json
```

### 검증

설정이 완료되었는지 확인:

```bash
python config/settings.py
```

정상적으로 설정되었다면 다음과 같은 출력을 볼 수 있습니다:

```
============================================================
🎓 AI Learning Agent - 현재 설정
============================================================

🤖 OpenAI API:
  - API Key: sk-pr●●●●●●●●●●●●abc
  - Model: gpt-4o-mini
  ...

✅ 환경 설정이 정상적으로 완료되었습니다!
```

---

## 🔒 보안 주의사항

### API 키 보호
- ✅ `.env` 파일은 절대 Git에 커밋하지 마세요 (`.gitignore`에 포함됨)
- ✅ API 키를 코드에 직접 작성하지 마세요
- ✅ 공개 저장소에 API 키를 올리지 마세요
- ✅ 주기적으로 API 키를 재발급하세요

### API 키가 노출된 경우
1. **즉시 해당 키를 무효화**
   - OpenAI: https://platform.openai.com/api-keys → 삭제
   - Notion: https://www.notion.so/my-integrations → Revoke
   - Google Cloud: Credentials 페이지 → 삭제
2. **새 키 발급** 및 `.env` 파일 업데이트
3. **비용 확인** (불법 사용 여부)

---

## 💰 비용 관리

### OpenAI API 비용 모니터링

1. **사용량 확인**:
   - https://platform.openai.com/usage
   - 실시간 토큰 사용량 확인 가능

2. **예산 설정**:
   - https://platform.openai.com/account/limits
   - 월 $10-20 제한 권장

3. **비용 절감 팁**:
   - `OPENAI_MODEL=gpt-4o-mini` 사용 (GPT-4 대비 15배 저렴)
   - `MAX_CONVERSATION_HISTORY=10` 설정 (대화 히스토리 제한)
   - `OPENAI_MAX_TOKENS=2000` 설정 (응답 길이 제한)

### 일반적인 사용량 예시

| 활동 | 예상 비용 |
|------|----------|
| 학습 자료 1개 생성 (YouTube 검색 + Notion 정리) | ~$0.05 |
| 복습 노트 확인 (Vector DB 검색 포함) | ~$0.01 |
| 연습 문제 5개 생성 | ~$0.03 |
| **월간 (하루 5회 사용)** | **~$5-10** |

---

## 🆘 문제 해결

### OpenAI API 오류

**"Incorrect API key"**
- API 키를 다시 확인하세요
- 앞뒤 공백이 없는지 확인
- `sk-proj-`로 시작하는지 확인

**"Rate limit exceeded"**
- 너무 많은 요청을 보냈습니다
- 몇 분 기다린 후 재시도
- `FUNCTION_TIMEOUT` 설정 확인

**"Insufficient quota"**
- 무료 크레딧을 모두 사용했거나 예산 초과
- 결제 수단 추가 필요

### Notion API 오류

**"Unauthorized"**
- Integration Token이 올바른지 확인
- Notion 워크스페이스에서 Integration 연결 확인

**"Database not found"**
- Database ID가 올바른지 확인
- Integration이 해당 데이터베이스에 연결되어 있는지 확인

**"Insufficient permissions"**
- Integration Capabilities에서 필요한 권한 활성화
- Read, Insert, Update 권한 확인

### YouTube API 오류

**"API key not valid"**
- API 키 확인
- Google Cloud Console에서 YouTube Data API v3 활성화 확인

**"Quota exceeded"**
- 일일 할당량 초과 (10,000 units)
- 내일까지 기다리거나 할당량 증가 요청

---

## 📚 추가 자료

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Notion API Reference](https://developers.notion.com/reference)
- [YouTube Data API v3](https://developers.google.com/youtube/v3)
- [Google Calendar API](https://developers.google.com/calendar/api)

---

API 키 발급이 완료되었다면 [개발 가이드](DEVELOPMENT.md)로 이동하여 프로젝트를 시작하세요!
