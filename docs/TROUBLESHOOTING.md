# 🆘 문제 해결 가이드

프로젝트 개발 및 사용 중 발생할 수 있는 문제들과 해결 방법을 정리했습니다.

## 📋 목차

- [MCP 서버 관련](#mcp-서버-관련)
- [API 연결 문제](#api-연결-문제)
- [환경 설정 문제](#환경-설정-문제)
- [데이터베이스 문제](#데이터베이스-문제)

---

## MCP 서버 관련

### Q1: "MCP 서버 연결 실패"

**증상**: `Failed to connect to MCP server` 에러

**원인**:
- Node.js 미설치 또는 버전 낮음
- MCP 서버 패키지 설치 안 됨
- 환경변수 경로 오류

**해결**:
```bash
# Node.js 버전 확인 (v18 이상 필요)
node --version

# MCP 서버 재설치
npm install -g @modelcontextprotocol/server-youtube
npm install -g @modelcontextprotocol/server-notion

# MCP 서버 수동 테스트
npx @modelcontextprotocol/server-youtube
# → 정상이면 "MCP server started" 메시지 출력
```

---

## API 연결 문제

### Q2: "OpenAI API 토큰 초과"

**증상**: `Rate limit exceeded` 또는 비용 급증

**해결**:
1. **즉시 조치**:
   - 대화 히스토리 제한 (최근 5개만)
   - 캐싱 활성화

2. **장기 해결**:
   - 프롬프트 최적화 (불필요한 설명 제거)
   - `OPENAI_MODEL=gpt-4o-mini` 사용
   - 배치 처리 활용

3. **예산 설정**:
   - OpenAI Dashboard → Usage limits → $10 설정

### Q3: "Notion API 권한 오류"

**증상**: `403 Forbidden` 또는 `Integration not found`

**원인**:
- Integration이 페이지에 연결 안 됨
- API 키 만료 또는 오타

**해결**:
1. Notion 워크스페이스에서 학습 노트 페이지 열기
2. 우측 상단 "..." → "Connections" 클릭
3. 만든 Integration 선택
4. .env 파일의 NOTION_API_KEY 재확인

### Q4: "자막 추출 실패"

**증상**: 영상마다 자막 없음 에러

**원인**:
- 해당 영상에 실제로 자막 없음
- 언어 설정 불일치

**해결**:
- 자막 없을 때 영상 설명으로 대체 (코드에 구현)
- 검색 쿼리에 "자막" 키워드 추가
- 언어 파라미터 확인 (ko/en)

---

## 환경 설정 문제

### Q5: ".env 파일을 찾을 수 없음"

**해결**:
```bash
# .env.example 복사
cp .env.example .env

# 또는 자동 설정 스크립트 실행
python scripts/setup_env.py
```

### Q6: "환경 변수가 로드되지 않음"

**해결**:
```python
# config/settings.py에서 검증
python config/settings.py
```

---

## 데이터베이스 문제

### Q7: "ChromaDB 초기화 실패"

**해결**:
```bash
# data 디렉토리 권한 확인
chmod -R 755 data/

# ChromaDB 재설치
pip uninstall chromadb
pip install chromadb
```

### Q8: "SQLite 데이터베이스 잠금"

**해결**:
```bash
# 데이터베이스 파일 삭제 후 재생성
rm data/learning.db
python scripts/init_db.py
```

---

더 자세한 내용은 [API 설정 가이드](API_SETUP.md)를 참조하세요.
