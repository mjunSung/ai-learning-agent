#!/usr/bin/env python3
"""
데이터베이스 초기화 스크립트

SQLite 데이터베이스와 ChromaDB를 초기화합니다.
"""

import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import settings
from src.storage.models import create_db_engine, create_tables


def init_sqlite():
    """SQLite 데이터베이스 초기화"""
    print("\n" + "="*60)
    print("📊 SQLite 데이터베이스 초기화")
    print("="*60)

    db_path = settings.SQLITE_DB_PATH
    print(f"\n데이터베이스 경로: {db_path}")

    # 부모 디렉토리 생성
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    # 엔진 생성 및 테이블 생성
    engine = create_db_engine(db_path)
    create_tables(engine)

    print(f"\n✅ SQLite 데이터베이스 초기화 완료: {db_path}\n")


def init_chroma():
    """ChromaDB 초기화"""
    print("\n" + "="*60)
    print("🧠 ChromaDB 초기화")
    print("="*60)

    chroma_path = settings.CHROMA_PERSIST_DIRECTORY
    print(f"\nChromaDB 경로: {chroma_path}")

    # 디렉토리 생성
    Path(chroma_path).mkdir(parents=True, exist_ok=True)

    print(f"\n✅ ChromaDB 디렉토리 생성 완료: {chroma_path}")
    print("   (실제 초기화는 vector_store.py에서 수행됩니다)\n")


def init_directories():
    """필요한 디렉토리 생성"""
    print("\n" + "="*60)
    print("📁 데이터 디렉토리 생성")
    print("="*60 + "\n")

    directories = [
        settings.LOCAL_NOTES_PATH,
        Path(settings.LOG_FILE_PATH).parent,
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ {directory}")

    print()


def main():
    """메인 함수"""
    print("\n" + "="*60)
    print("🎓 AI Learning Agent - 데이터베이스 초기화")
    print("="*60)

    try:
        # 1. 디렉토리 생성
        init_directories()

        # 2. SQLite 초기화
        init_sqlite()

        # 3. ChromaDB 초기화
        init_chroma()

        print("="*60)
        print("🎉 모든 초기화 작업이 완료되었습니다!")
        print("="*60 + "\n")

        print("다음 단계:")
        print("  1. API 연결 테스트: python scripts/test_api.py")
        print("  2. 애플리케이션 실행: streamlit run src/ui/app.py\n")

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
