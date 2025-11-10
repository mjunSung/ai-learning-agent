"""
환경 변수 설정 관리 모듈

.env 파일에서 환경 변수를 로드하고 검증합니다.
"""

import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
import sys

# 프로젝트 루트 디렉토리
PROJECT_ROOT = Path(__file__).parent.parent

# .env 파일 로드
env_path = PROJECT_ROOT / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    print(f"⚠️  경고: .env 파일을 찾을 수 없습니다: {env_path}")
    print(f"💡 .env.example 파일을 복사하여 .env 파일을 생성하세요:")
    print(f"   cp .env.example .env")


class Settings:
    """환경 변수 설정 클래스"""

    # =====================================================
    # OpenAI API 설정
    # =====================================================
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_EMBEDDING_MODEL: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    OPENAI_TEMPERATURE: float = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    OPENAI_MAX_TOKENS: int = int(os.getenv("OPENAI_MAX_TOKENS", "2000"))

    # =====================================================
    # Notion API 설정
    # =====================================================
    NOTION_API_KEY: str = os.getenv("NOTION_API_KEY", "")
    NOTION_PARENT_PAGE_ID: str = os.getenv("NOTION_PARENT_PAGE_ID", "")
    # 하위 호환성을 위해 DATABASE_ID도 지원
    NOTION_DATABASE_ID: str = os.getenv("NOTION_DATABASE_ID", "") or os.getenv("NOTION_PARENT_PAGE_ID", "")

    # =====================================================
    # YouTube API 설정
    # =====================================================
    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")

    # =====================================================
    # Google Calendar API 설정
    # =====================================================
    GOOGLE_CALENDAR_CREDENTIALS_PATH: str = os.getenv(
        "GOOGLE_CALENDAR_CREDENTIALS_PATH",
        str(PROJECT_ROOT / "credentials.json")
    )
    GOOGLE_CALENDAR_ID: str = os.getenv("GOOGLE_CALENDAR_ID", "primary")

    # =====================================================
    # 데이터 저장 경로
    # =====================================================
    CHROMA_PERSIST_DIRECTORY: str = os.getenv(
        "CHROMA_PERSIST_DIRECTORY",
        str(PROJECT_ROOT / "data" / "chroma_db")
    )
    SQLITE_DB_PATH: str = os.getenv(
        "SQLITE_DB_PATH",
        str(PROJECT_ROOT / "data" / "learning.db")
    )
    LOCAL_NOTES_PATH: str = os.getenv(
        "LOCAL_NOTES_PATH",
        str(PROJECT_ROOT / "data" / "notes")
    )

    # =====================================================
    # AI 에이전트 설정
    # =====================================================
    MAX_AGENT_ITERATIONS: int = int(os.getenv("MAX_AGENT_ITERATIONS", "10"))
    FUNCTION_TIMEOUT: int = int(os.getenv("FUNCTION_TIMEOUT", "30"))
    MAX_CONVERSATION_HISTORY: int = int(os.getenv("MAX_CONVERSATION_HISTORY", "10"))

    # =====================================================
    # MCP 서버 설정
    # =====================================================
    MCP_TIMEOUT: int = int(os.getenv("MCP_TIMEOUT", "10"))
    MCP_RETRY_COUNT: int = int(os.getenv("MCP_RETRY_COUNT", "3"))

    # =====================================================
    # 학습 설정
    # =====================================================
    REVIEW_INTERVALS: List[int] = [
        int(x.strip()) for x in os.getenv("REVIEW_INTERVALS", "1,3,7,14,30").split(",")
    ]
    MAX_YOUTUBE_RESULTS: int = int(os.getenv("MAX_YOUTUBE_RESULTS", "5"))
    PREFERRED_LANGUAGE: str = os.getenv("PREFERRED_LANGUAGE", "ko")
    MAX_VECTOR_SEARCH_RESULTS: int = int(os.getenv("MAX_VECTOR_SEARCH_RESULTS", "3"))

    # =====================================================
    # 로깅 설정
    # =====================================================
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE_PATH: str = os.getenv(
        "LOG_FILE_PATH",
        str(PROJECT_ROOT / "logs" / "app.log")
    )
    LOG_API_COSTS: bool = os.getenv("LOG_API_COSTS", "true").lower() == "true"

    # =====================================================
    # 개발 모드
    # =====================================================
    DEV_MODE: bool = os.getenv("DEV_MODE", "false").lower() == "true"
    MOCK_API_CALLS: bool = os.getenv("MOCK_API_CALLS", "false").lower() == "true"

    @classmethod
    def validate(cls) -> tuple[bool, List[str]]:
        """
        필수 환경 변수가 설정되어 있는지 검증

        Returns:
            (is_valid, missing_keys): 검증 결과와 누락된 키 목록
        """
        missing_keys = []

        # 필수 API 키 검증
        if not cls.OPENAI_API_KEY or cls.OPENAI_API_KEY == "sk-proj-your-key-here":
            missing_keys.append("OPENAI_API_KEY")

        if not cls.NOTION_API_KEY or cls.NOTION_API_KEY == "secret_your-notion-key-here":
            missing_keys.append("NOTION_API_KEY")

        # Notion Page ID 또는 Database ID 확인
        if not cls.NOTION_PARENT_PAGE_ID or cls.NOTION_PARENT_PAGE_ID in ["your-database-id-here", "your-page-id-here"]:
            if not cls.NOTION_DATABASE_ID or cls.NOTION_DATABASE_ID in ["your-database-id-here", "your-page-id-here"]:
                missing_keys.append("NOTION_PARENT_PAGE_ID (또는 NOTION_DATABASE_ID)")

        is_valid = len(missing_keys) == 0
        return is_valid, missing_keys

    @classmethod
    def ensure_data_directories(cls):
        """데이터 저장 디렉토리 생성"""
        directories = [
            Path(cls.CHROMA_PERSIST_DIRECTORY),
            Path(cls.SQLITE_DB_PATH).parent,
            Path(cls.LOCAL_NOTES_PATH),
            Path(cls.LOG_FILE_PATH).parent,
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def print_config(cls):
        """현재 설정 출력 (민감한 정보는 마스킹)"""
        print("\n" + "="*60)
        print("🎓 AI Learning Agent - 현재 설정")
        print("="*60)

        print("\n🤖 OpenAI API:")
        print(f"  - API Key: {cls._mask_key(cls.OPENAI_API_KEY)}")
        print(f"  - Model: {cls.OPENAI_MODEL}")
        print(f"  - Embedding Model: {cls.OPENAI_EMBEDDING_MODEL}")
        print(f"  - Temperature: {cls.OPENAI_TEMPERATURE}")

        print("\n📝 Notion API:")
        print(f"  - API Key: {cls._mask_key(cls.NOTION_API_KEY)}")
        print(f"  - Parent Page ID: {cls._mask_key(cls.NOTION_PARENT_PAGE_ID)}")

        print("\n📹 YouTube API:")
        youtube_status = "✅ 설정됨" if cls.YOUTUBE_API_KEY else "⚠️  미설정 (선택)"
        print(f"  - API Key: {youtube_status}")

        print("\n📅 Google Calendar API:")
        calendar_status = "✅ 설정됨" if Path(cls.GOOGLE_CALENDAR_CREDENTIALS_PATH).exists() else "⚠️  미설정 (선택)"
        print(f"  - Credentials: {calendar_status}")

        print("\n💾 데이터 저장 경로:")
        print(f"  - ChromaDB: {cls.CHROMA_PERSIST_DIRECTORY}")
        print(f"  - SQLite: {cls.SQLITE_DB_PATH}")
        print(f"  - 로컬 노트: {cls.LOCAL_NOTES_PATH}")

        print("\n🔁 학습 설정:")
        print(f"  - 복습 간격: {cls.REVIEW_INTERVALS}일")
        print(f"  - YouTube 검색 결과: 최대 {cls.MAX_YOUTUBE_RESULTS}개")
        print(f"  - 선호 언어: {cls.PREFERRED_LANGUAGE}")

        print("\n🔧 에이전트 설정:")
        print(f"  - 최대 반복 횟수: {cls.MAX_AGENT_ITERATIONS}")
        print(f"  - 대화 히스토리: {cls.MAX_CONVERSATION_HISTORY}개")

        print("\n📊 로깅:")
        print(f"  - 로그 레벨: {cls.LOG_LEVEL}")
        print(f"  - API 비용 로깅: {'✅' if cls.LOG_API_COSTS else '❌'}")

        print("\n🛠️  개발 모드:")
        print(f"  - DEV_MODE: {'✅' if cls.DEV_MODE else '❌'}")
        print(f"  - MOCK_API_CALLS: {'✅' if cls.MOCK_API_CALLS else '❌'}")

        print("\n" + "="*60 + "\n")

    @staticmethod
    def _mask_key(key: str) -> str:
        """API 키를 마스킹 처리"""
        if not key or key in ["sk-proj-your-key-here", "secret_your-notion-key-here", "your-database-id-here", "your-youtube-api-key-here"]:
            return "❌ 미설정"
        if len(key) <= 8:
            return "●" * len(key)
        return key[:4] + "●" * (len(key) - 8) + key[-4:]


# 싱글톤 설정 인스턴스
settings = Settings()


def check_environment() -> bool:
    """
    환경 설정 검증 및 초기화

    Returns:
        bool: 환경 설정이 유효한 경우 True
    """
    # 데이터 디렉토리 생성
    settings.ensure_data_directories()

    # 설정 검증
    is_valid, missing_keys = settings.validate()

    if not is_valid:
        print("\n" + "="*60)
        print("❌ 필수 환경 변수가 설정되지 않았습니다!")
        print("="*60)
        print("\n누락된 환경 변수:")
        for key in missing_keys:
            print(f"  - {key}")

        print(f"\n💡 다음 단계를 수행하세요:")
        print(f"  1. .env.example 파일을 복사하여 .env 파일 생성:")
        print(f"     cp .env.example .env")
        print(f"\n  2. .env 파일을 열어서 누락된 값들을 입력하세요")
        print(f"\n  3. API 키 발급 방법은 docs/API_SETUP.md를 참조하세요")
        print("\n" + "="*60 + "\n")

        return False

    # 개발 모드가 아닌 경우 설정 출력
    if not settings.DEV_MODE:
        settings.print_config()

    return True


if __name__ == "__main__":
    """환경 설정 검증 및 출력"""
    if check_environment():
        print("✅ 환경 설정이 정상적으로 완료되었습니다!")
        sys.exit(0)
    else:
        print("❌ 환경 설정에 문제가 있습니다. 위의 안내를 따라 수정해주세요.")
        sys.exit(1)
