# 🔌 MCP (Model Context Protocol) 완벽 가이드

이 문서는 MCP Protocol이 무엇이고, 왜 사용하며, 어떻게 설정하는지 설명합니다.

## 📋 목차

- [MCP란?](#mcp란)
- [왜 MCP를 사용하나?](#왜-mcp를-사용하나)
- [MCP 작동 원리](#mcp-작동-원리)
- [MCP 서버 설치 및 설정](#mcp-서버-설치-및-설정)
- [사용 가능한 MCP 서버](#사용-가능한-mcp-서버)
- [MCP 서버 테스트](#mcp-서버-테스트)
- [커스텀 MCP 서버 만들기](#커스텀-mcp-서버-만들기)

---

## MCP란?

**MCP (Model Context Protocol)**는 AI 모델이 외부 도구와 데이터를 표준화된 방식으로 사용할 수 있게 하는 오픈 프로토콜입니다.

### 핵심 개념

```
┌─────────────┐         MCP Protocol        ┌─────────────┐
│             │◄──────────────────────────►│             │
│  AI Agent   │    (JSON-RPC over stdio)   │  MCP Server │
│  (Python)   │                            │  (Node.js)  │
│             │                            │             │
└─────────────┘                            └──────┬──────┘
                                                  │
                                                  │
                                          ┌───────▼────────┐
                                          │  External API  │
                                          │  (YouTube,     │
                                          │   Notion, etc) │
                                          └────────────────┘
```

### 주요 특징

1. **표준화된 인터페이스**: 모든 도구가 동일한 방식으로 통신
2. **언어 독립적**: Python 에이전트 ↔ Node.js 서버 통신 가능
3. **플러그인 구조**: 새 도구를 쉽게 추가/제거
4. **재사용 가능**: 한 번 만든 MCP 서버를 여러 AI 앱에서 사용

---

## 왜 MCP를 사용하나?

### 기존 방식의 문제점

#### ❌ 직접 API 호출 방식
```python
# YouTube
import google.auth
from googleapiclient.discovery import build
youtube = build('youtube', 'v3', ...)
results = youtube.search().list(...).execute()

# Notion
from notion_client import Client
notion = Client(auth=...)
notion.pages.create(...)

# Google Calendar
from googleapiclient.discovery import build
calendar = build('calendar', 'v3', ...)
calendar.events().insert(...).execute()
```

**문제점**:
- 각 API마다 다른 클라이언트, 다른 인증 방식
- 에이전트 코드가 API 세부 사항에 의존
- 새 도구 추가 시 에이전트 코드 수정 필요
- 다른 프로젝트에서 재사용 어려움

#### ❌ LangChain Tools 방식
```python
from langchain.tools import YouTubeTool, NotionTool

tools = [YouTubeTool(), NotionTool()]
agent = Agent(tools=tools)
```

**문제점**:
- LangChain 프레임워크에 종속
- 무거운 의존성 (langchain, langchain-community 등)
- 도구 간 일관성 부족
- 커스텀 도구 만들기 복잡

### ✅ MCP 방식의 장점

```python
# AI Agent 코드 (간소화)
from mcp import MCPClient

# 모든 MCP 서버는 동일한 방식으로 연결
youtube_client = MCPClient("youtube")
notion_client = MCPClient("notion")
calendar_client = MCPClient("calendar")

# 통일된 인터페이스
results = youtube_client.call_tool("search", {"query": "React"})
notion_client.call_tool("create_page", {...})
```

**장점**:
1. **표준화**: 모든 도구가 동일한 인터페이스
2. **분리**: 에이전트는 MCP 프로토콜만 알면 됨, API 세부사항 몰라도 OK
3. **확장성**: 새 MCP 서버만 추가하면 끝
4. **재사용성**: 다른 AI 앱에서도 같은 MCP 서버 사용
5. **유지보수**: 각 서버를 독립적으로 업데이트 가능

---

## MCP 작동 원리

### 통신 흐름

```
1. AI Agent가 MCP Server 프로세스 실행
   ├─ Node.js 프로세스로 MCP 서버 시작
   └─ stdio(stdin/stdout)를 통해 통신 채널 생성

2. 초기화 요청 (Handshake)
   Agent → Server: {"jsonrpc": "2.0", "method": "initialize", ...}
   Server → Agent: {"result": {"capabilities": [...]}}

3. 도구 목록 조회
   Agent → Server: {"method": "tools/list"}
   Server → Agent: {"result": {"tools": [
                      {"name": "search", "description": "..."},
                      {"name": "get_transcript", "description": "..."}
                    ]}}

4. 도구 실행
   Agent → Server: {"method": "tools/call",
                    "params": {"name": "search",
                               "arguments": {"query": "React"}}}
   Server → Agent: {"result": {"content": [...]}}

5. 종료
   Agent → Server: {"method": "shutdown"}
```

### JSON-RPC 2.0 형식

MCP는 **JSON-RPC 2.0** 프로토콜을 사용합니다.

**요청 예시**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "search_youtube_videos",
    "arguments": {
      "query": "React Hooks tutorial",
      "max_results": 5,
      "language": "ko"
    }
  }
}
```

**응답 예시**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "[{\"video_id\": \"abc123\", \"title\": \"React Hooks 완벽 가이드\", ...}]"
      }
    ]
  }
}
```

---

## MCP 서버 설치 및 설정

### 사전 요구사항

- **Node.js 18 이상** 설치 확인:
  ```bash
  node --version
  # v18.0.0 이상이어야 함
  ```

### 1. YouTube MCP Server

#### 설치
```bash
npm install -g @modelcontextprotocol/server-youtube
```

#### 테스트
```bash
# MCP 서버 직접 실행 (개발 모드)
npx @modelcontextprotocol/server-youtube
```

정상 실행되면 다음과 같은 메시지가 표시됩니다:
```
MCP YouTube Server started
Waiting for initialization...
```

#### Python에서 연결

```python
import subprocess
import json

# MCP 서버 프로세스 시작
process = subprocess.Popen(
    ["npx", "@modelcontextprotocol/server-youtube"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

# 초기화 요청
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "1.0.0",
        "capabilities": {}
    }
}

process.stdin.write(json.dumps(init_request) + "\n")
process.stdin.flush()

# 응답 읽기
response = process.stdout.readline()
print(json.loads(response))
```

### 2. Notion MCP Server

#### 설치
```bash
npm install -g @modelcontextprotocol/server-notion
```

#### 환경 변수 설정
Notion MCP 서버는 API 키가 필요합니다:

```bash
export NOTION_API_KEY=secret_your-notion-key
```

또는 MCP 서버 실행 시 환경 변수 전달:

```python
import subprocess
import os

env = os.environ.copy()
env["NOTION_API_KEY"] = "secret_your-key"

process = subprocess.Popen(
    ["npx", "@modelcontextprotocol/server-notion"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    env=env
)
```

### 3. Google Calendar MCP Server

> **참고**: 현재 공식 MCP Calendar 서버가 없을 수 있습니다. 필요시 커스텀 MCP 서버를 작성해야 합니다.

#### 대안: 커스텀 MCP 서버 작성
[커스텀 MCP 서버 만들기](#커스텀-mcp-서버-만들기) 섹션 참조

---

## 사용 가능한 MCP 서버

### 공식 MCP 서버

| 서버 이름 | npm 패키지 | 용도 |
|----------|-----------|------|
| YouTube | `@modelcontextprotocol/server-youtube` | 영상 검색, 자막 추출 |
| Notion | `@modelcontextprotocol/server-notion` | 페이지 CRUD |
| Filesystem | `@modelcontextprotocol/server-filesystem` | 파일 읽기/쓰기 |
| PostgreSQL | `@modelcontextprotocol/server-postgres` | DB 쿼리 |

### 커뮤니티 MCP 서버

- **GitHub**: GitHub 이슈, PR 관리
- **Slack**: 메시지 전송, 채널 관리
- **Email**: 이메일 전송
- **Web Scraper**: 웹 페이지 크롤링

> 전체 목록: https://github.com/modelcontextprotocol/servers

---

## MCP 서버 테스트

### 방법 1: CLI 도구 사용

MCP Inspector를 사용하여 MCP 서버를 테스트할 수 있습니다:

```bash
# MCP Inspector 설치
npm install -g @modelcontextprotocol/inspector

# YouTube MCP 서버 검사
mcp-inspector @modelcontextprotocol/server-youtube
```

### 방법 2: Python 스크립트로 테스트

```python
# scripts/test_mcp.py
import subprocess
import json
import sys

def test_mcp_server(server_command):
    """MCP 서버 테스트"""
    print(f"🔍 테스트 중: {server_command}")

    # MCP 서버 시작
    process = subprocess.Popen(
        server_command.split(),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # 1. 초기화
    print("\n1️⃣ 초기화 요청...")
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "1.0.0",
            "capabilities": {}
        }
    }

    process.stdin.write(json.dumps(init_request) + "\n")
    process.stdin.flush()

    response = json.loads(process.stdout.readline())
    print(f"✅ 초기화 성공: {response.get('result', {}).get('serverInfo')}")

    # 2. 도구 목록 조회
    print("\n2️⃣ 도구 목록 조회...")
    tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }

    process.stdin.write(json.dumps(tools_request) + "\n")
    process.stdin.flush()

    response = json.loads(process.stdout.readline())
    tools = response.get('result', {}).get('tools', [])
    print(f"✅ 사용 가능한 도구: {len(tools)}개")
    for tool in tools:
        print(f"  - {tool['name']}: {tool.get('description', 'N/A')}")

    # 종료
    process.terminate()
    print("\n✅ 테스트 완료!\n")

if __name__ == "__main__":
    # YouTube MCP 서버 테스트
    test_mcp_server("npx @modelcontextprotocol/server-youtube")
```

실행:
```bash
python scripts/test_mcp.py
```

---

## 커스텀 MCP 서버 만들기

공식 MCP 서버가 없는 경우 직접 만들 수 있습니다.

### Google Calendar MCP Server 예시

#### 1. 프로젝트 생성

```bash
mkdir mcp-server-calendar
cd mcp-server-calendar
npm init -y
npm install @modelcontextprotocol/sdk googleapis
```

#### 2. server.js 작성

```javascript
#!/usr/bin/env node

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { google } from "googleapis";
import fs from "fs";

const server = new Server(
  {
    name: "calendar-server",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Google Calendar 초기화
const credentials = JSON.parse(fs.readFileSync(process.env.GOOGLE_CALENDAR_CREDENTIALS_PATH));
const auth = new google.auth.GoogleAuth({
  credentials,
  scopes: ["https://www.googleapis.com/auth/calendar"],
});
const calendar = google.calendar({ version: "v3", auth });

// 도구 정의
server.setRequestHandler("tools/list", async () => {
  return {
    tools: [
      {
        name: "create_event",
        description: "Create a new calendar event",
        inputSchema: {
          type: "object",
          properties: {
            summary: { type: "string", description: "Event title" },
            start: { type: "string", description: "Start time (ISO 8601)" },
            end: { type: "string", description: "End time (ISO 8601)" },
            description: { type: "string", description: "Event description" },
          },
          required: ["summary", "start", "end"],
        },
      },
      {
        name: "list_events",
        description: "List upcoming calendar events",
        inputSchema: {
          type: "object",
          properties: {
            maxResults: { type: "number", description: "Max number of events" },
          },
        },
      },
    ],
  };
});

// 도구 실행
server.setRequestHandler("tools/call", async (request) => {
  const { name, arguments: args } = request.params;

  if (name === "create_event") {
    const event = {
      summary: args.summary,
      description: args.description,
      start: { dateTime: args.start },
      end: { dateTime: args.end },
    };

    const result = await calendar.events.insert({
      calendarId: "primary",
      resource: event,
    });

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(result.data),
        },
      ],
    };
  }

  if (name === "list_events") {
    const result = await calendar.events.list({
      calendarId: "primary",
      timeMin: new Date().toISOString(),
      maxResults: args.maxResults || 10,
      singleEvents: true,
      orderBy: "startTime",
    });

    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(result.data.items),
        },
      ],
    };
  }

  throw new Error(`Unknown tool: ${name}`);
});

// 서버 시작
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Calendar MCP server running on stdio");
}

main().catch(console.error);
```

#### 3. package.json 수정

```json
{
  "name": "mcp-server-calendar",
  "version": "1.0.0",
  "type": "module",
  "bin": {
    "mcp-server-calendar": "./server.js"
  },
  "dependencies": {
    "@modelcontextprotocol/sdk": "^1.0.0",
    "googleapis": "^130.0.0"
  }
}
```

#### 4. 실행 권한 부여 및 설치

```bash
chmod +x server.js
npm link
```

#### 5. Python에서 사용

```python
import subprocess
import os

env = os.environ.copy()
env["GOOGLE_CALENDAR_CREDENTIALS_PATH"] = "./credentials.json"

process = subprocess.Popen(
    ["mcp-server-calendar"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    env=env
)

# 이제 다른 MCP 서버와 동일하게 사용
```

---

## MCP 서버 관리

### config/mcp_config.json

프로젝트의 MCP 서버 설정을 중앙에서 관리:

```json
{
  "mcpServers": {
    "youtube": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-youtube"],
      "env": {}
    },
    "notion": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-notion"],
      "env": {
        "NOTION_API_KEY": "${NOTION_API_KEY}"
      }
    },
    "calendar": {
      "command": "mcp-server-calendar",
      "args": [],
      "env": {
        "GOOGLE_CALENDAR_CREDENTIALS_PATH": "${GOOGLE_CALENDAR_CREDENTIALS_PATH}"
      }
    }
  }
}
```

### MCP Manager 유틸리티

```python
# src/mcp/manager.py
import json
import subprocess
from pathlib import Path
from typing import Dict, Any

class MCPManager:
    def __init__(self, config_path: str = "config/mcp_config.json"):
        with open(config_path) as f:
            self.config = json.load(f)
        self.processes: Dict[str, subprocess.Popen] = {}

    def start_server(self, server_name: str) -> subprocess.Popen:
        """MCP 서버 시작"""
        server_config = self.config["mcpServers"][server_name]

        # 환경 변수 준비
        env = os.environ.copy()
        for key, value in server_config.get("env", {}).items():
            # ${VAR} 형식을 실제 환경 변수로 치환
            if value.startswith("${") and value.endswith("}"):
                env_var = value[2:-1]
                env[key] = os.getenv(env_var, "")
            else:
                env[key] = value

        # 프로세스 시작
        process = subprocess.Popen(
            [server_config["command"]] + server_config["args"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            env=env
        )

        self.processes[server_name] = process
        return process

    def stop_all(self):
        """모든 MCP 서버 종료"""
        for process in self.processes.values():
            process.terminate()
```

---

## 참고 자료

- [MCP 공식 문서](https://modelcontextprotocol.io/)
- [MCP GitHub Repository](https://github.com/modelcontextprotocol/protocol)
- [MCP SDK (TypeScript)](https://github.com/modelcontextprotocol/sdk)
- [공식 MCP 서버 목록](https://github.com/modelcontextprotocol/servers)

---

MCP 설정이 완료되었다면 [개발 가이드](DEVELOPMENT.md)로 이동하여 에이전트를 구현하세요!
