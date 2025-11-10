#!/usr/bin/env python3
"""
환경 설정 도우미 스크립트

대화형으로 API 키를 입력받아 .env 파일을 생성합니다.
"""

import os
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).parent.parent


def print_header():
    """헤더 출력"""
    print("\n" + "="*70)
    print("🎓 AI Learning Agent - 환경 설정 도우미")
    print("="*70)
    print("\n이 스크립트는 .env 파일을 생성하고 필요한 API 키를 설정합니다.")
    print("각 항목에 대해 안내를 드리니, 값을 입력하거나 Enter를 눌러 건너뛰세요.\n")


def get_input(prompt: str, default: str = "", required: bool = False, secret: bool = False) -> str:
    """사용자 입력 받기"""
    if default:
        full_prompt = f"{prompt} [{default}]: "
    else:
        full_prompt = f"{prompt}: "

    if required:
        full_prompt = f"✅ (필수) {full_prompt}"
    else:
        full_prompt = f"⚪ (선택) {full_prompt}"

    while True:
        value = input(full_prompt).strip()

        if not value:
            if required:
                print("   ❌ 필수 항목입니다. 값을 입력해주세요.")
                continue
            return default

        return value


def setup_openai():
    """OpenAI API 설정"""
    print("\n" + "-"*70)
    print("🤖 OpenAI API 설정")
    print("-"*70)
    print("AI 에이전트의 두뇌(GPT-4o-mini) 및 임베딩 생성에 사용됩니다.")
    print("발급 위치: https://platform.openai.com/api-keys")
    print("비용: GPT-4o-mini $0.15/1M tokens, 신규 가입 시 $5 무료 크레딧\n")

    api_key = get_input(
        "OpenAI API Key (sk-proj-... 형식)",
        required=True,
        secret=True
    )

    model = get_input(
        "사용할 모델",
        default="gpt-4o-mini"
    )

    temperature = get_input(
        "응답 창의성 (0.0-2.0, 낮을수록 일관적)",
        default="0.7"
    )

    return {
        "OPENAI_API_KEY": api_key,
        "OPENAI_MODEL": model,
        "OPENAI_TEMPERATURE": temperature,
    }


def setup_notion():
    """Notion API 설정"""
    print("\n" + "-"*70)
    print("📝 Notion API 설정")
    print("-"*70)
    print("학습 노트를 Notion 페이지로 저장하는 데 사용됩니다.")
    print("발급 방법: docs/API_SETUP.md 참조")
    print("Integration 생성: https://www.notion.so/my-integrations\n")

    api_key = get_input(
        "Notion Integration Token (secret_... 형식)",
        required=True,
        secret=True
    )

    print("\n💡 Database ID 가져오는 방법:")
    print("   1. Notion에서 학습 노트용 데이터베이스 페이지 생성")
    print("   2. 페이지 URL에서 database_id 복사")
    print("   3. https://notion.so/workspace/{database_id}?v=...\n")

    database_id = get_input(
        "Notion Database ID (32자 영숫자)",
        required=True
    )

    return {
        "NOTION_API_KEY": api_key,
        "NOTION_DATABASE_ID": database_id,
    }


def setup_youtube():
    """YouTube API 설정"""
    print("\n" + "-"*70)
    print("📹 YouTube Data API 설정 (선택)")
    print("-"*70)
    print("YouTube 영상 검색 및 메타데이터 조회에 사용됩니다.")
    print("발급: https://console.cloud.google.com")
    print("비용: 무료 (일일 10,000 quota)")
    print("참고: MCP 서버에서 자체 처리 가능하므로 선택사항입니다.\n")

    skip = input("YouTube API를 설정하시겠습니까? (y/N): ").strip().lower()
    if skip != 'y':
        print("⏭️  YouTube API 설정을 건너뜁니다.")
        return {}

    api_key = get_input(
        "YouTube API Key",
        required=False,
        secret=True
    )

    if api_key:
        return {"YOUTUBE_API_KEY": api_key}
    return {}


def setup_calendar():
    """Google Calendar API 설정"""
    print("\n" + "-"*70)
    print("📅 Google Calendar API 설정 (선택)")
    print("-"*70)
    print("복습 일정을 Google Calendar에 자동 등록하는 데 사용됩니다.")
    print("발급 방법: docs/API_SETUP.md 참조\n")

    skip = input("Google Calendar API를 설정하시겠습니까? (y/N): ").strip().lower()
    if skip != 'y':
        print("⏭️  Google Calendar API 설정을 건너뜁니다.")
        return {}

    print("\n💡 credentials.json 파일을 프로젝트 루트에 저장해주세요.")
    credentials_path = get_input(
        "credentials.json 파일 경로",
        default="./credentials.json"
    )

    return {
        "GOOGLE_CALENDAR_CREDENTIALS_PATH": credentials_path,
    }


def setup_learning_preferences():
    """학습 선호도 설정"""
    print("\n" + "-"*70)
    print("🔁 학습 설정")
    print("-"*70)

    intervals = get_input(
        "복습 간격 (일 단위, 쉼표로 구분)",
        default="1,3,7,14,30"
    )

    language = get_input(
        "선호 언어 (ko/en)",
        default="ko"
    )

    max_results = get_input(
        "YouTube 검색 결과 최대 개수",
        default="5"
    )

    return {
        "REVIEW_INTERVALS": intervals,
        "PREFERRED_LANGUAGE": language,
        "MAX_YOUTUBE_RESULTS": max_results,
    }


def create_env_file(config: dict):
    """환경 변수 파일 생성"""
    env_path = PROJECT_ROOT / ".env"

    # 기존 .env 파일이 있으면 백업
    if env_path.exists():
        backup_path = PROJECT_ROOT / ".env.backup"
        print(f"\n⚠️  기존 .env 파일을 {backup_path}로 백업합니다.")
        env_path.rename(backup_path)

    # .env.example 읽기
    example_path = PROJECT_ROOT / ".env.example"
    with open(example_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 설정 값 적용
    for key, value in config.items():
        # 기존 값을 새 값으로 교체
        import re
        pattern = f"{key}=.*"
        replacement = f"{key}={value}"
        content = re.sub(pattern, replacement, content)

    # .env 파일 저장
    with open(env_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"\n✅ .env 파일이 생성되었습니다: {env_path}")


def main():
    """메인 함수"""
    print_header()

    config = {}

    # 필수 설정
    config.update(setup_openai())
    config.update(setup_notion())

    # 선택 설정
    config.update(setup_youtube())
    config.update(setup_calendar())

    # 학습 선호도
    config.update(setup_learning_preferences())

    # .env 파일 생성
    create_env_file(config)

    # 검증
    print("\n" + "="*70)
    print("🔍 환경 설정 검증 중...")
    print("="*70)

    # settings.py로 검증
    sys.path.insert(0, str(PROJECT_ROOT))
    try:
        from config.settings import check_environment

        if check_environment():
            print("\n" + "="*70)
            print("🎉 환경 설정이 완료되었습니다!")
            print("="*70)
            print("\n다음 명령어로 프로젝트를 시작할 수 있습니다:")
            print("  python -m streamlit run src/ui/app.py")
            print("\n또는 개발을 시작하려면:")
            print("  docs/DEVELOPMENT.md 문서를 참조하세요")
            print("="*70 + "\n")
        else:
            print("\n⚠️  일부 설정이 누락되었습니다. 위의 안내를 참고하여 수정해주세요.")

    except Exception as e:
        print(f"\n❌ 검증 중 오류 발생: {e}")
        print("수동으로 .env 파일을 확인해주세요.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  설정이 중단되었습니다.")
        sys.exit(1)
