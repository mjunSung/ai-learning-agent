#!/usr/bin/env python3
"""
API 연결 테스트 스크립트

OpenAI, Notion API 연결을 테스트합니다.
"""

import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import settings
from openai import OpenAI
from notion_client import Client as NotionClient


def test_openai_api():
    """OpenAI API 연결 테스트"""
    print("\n" + "="*60)
    print("🤖 OpenAI API 테스트")
    print("="*60)

    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        # 1. GPT 모델 테스트
        print("\n1️⃣ GPT-4o-mini 테스트...")
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Hello, AI Learning Agent!' in Korean."}
            ],
            max_tokens=50
        )

        answer = response.choices[0].message.content
        print(f"✅ GPT 응답: {answer}")
        print(f"   모델: {response.model}")
        print(f"   토큰 사용: {response.usage.total_tokens}")

        # 2. Embedding 모델 테스트
        print("\n2️⃣ Embedding 모델 테스트...")
        embedding_response = client.embeddings.create(
            model=settings.OPENAI_EMBEDDING_MODEL,
            input="테스트 텍스트"
        )

        embedding = embedding_response.data[0].embedding
        print(f"✅ Embedding 생성 성공")
        print(f"   모델: {embedding_response.model}")
        print(f"   차원: {len(embedding)}")
        print(f"   토큰 사용: {embedding_response.usage.total_tokens}")

        print("\n✅ OpenAI API 테스트 성공!")
        return True

    except Exception as e:
        print(f"\n❌ OpenAI API 테스트 실패: {e}")
        return False


def test_notion_api():
    """Notion API 연결 테스트"""
    print("\n" + "="*60)
    print("📝 Notion API 테스트")
    print("="*60)

    try:
        client = NotionClient(auth=settings.NOTION_API_KEY)

        # 1. 인증 테스트 (사용자 정보 조회)
        print("\n1️⃣ Notion 인증 테스트...")
        user_info = client.users.me()
        print(f"✅ 인증 성공")
        print(f"   사용자: {user_info.get('name', 'N/A')}")
        print(f"   타입: {user_info.get('type', 'N/A')}")

        # 2. Page/Database 조회 테스트
        print("\n2️⃣ Parent Page 조회 테스트...")
        parent_id = settings.NOTION_PARENT_PAGE_ID
        print(f"   Parent ID: {parent_id}")

        try:
            page_info = client.pages.retrieve(page_id=parent_id)
            print(f"✅ Page 조회 성공")
            # 페이지 제목 추출
            title_property = page_info.get('properties', {}).get('title')
            if title_property:
                title_text = title_property.get('title', [])
                if title_text:
                    title = title_text[0].get('plain_text', 'N/A')
                    print(f"   페이지 제목: {title}")
        except Exception as e:
            # Page가 아니라 Database일 수도 있음
            try:
                db_info = client.databases.retrieve(database_id=parent_id)
                print(f"✅ Database 조회 성공")
                title = db_info.get('title', [{}])[0].get('plain_text', 'N/A')
                print(f"   Database 제목: {title}")
            except Exception as e2:
                print(f"⚠️  Page/Database 조회 실패: {e2}")
                print(f"   (Integration이 해당 페이지에 연결되어 있는지 확인하세요)")

        print("\n✅ Notion API 테스트 성공!")
        return True

    except Exception as e:
        print(f"\n❌ Notion API 테스트 실패: {e}")
        return False


def test_youtube_api():
    """YouTube API 연결 테스트 (선택)"""
    print("\n" + "="*60)
    print("📹 YouTube API 테스트 (선택)")
    print("="*60)

    if not settings.YOUTUBE_API_KEY or settings.YOUTUBE_API_KEY == "your-youtube-api-key-here":
        print("⏭️  YouTube API Key가 설정되지 않았습니다 (선택 사항)")
        return None

    try:
        import requests

        print("\n1️⃣ YouTube Search API 테스트...")
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet",
            "q": "python tutorial",
            "type": "video",
            "maxResults": 1,
            "key": settings.YOUTUBE_API_KEY
        }

        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()
        if "items" in data and len(data["items"]) > 0:
            video = data["items"][0]
            print(f"✅ 검색 성공")
            print(f"   제목: {video['snippet']['title']}")
            print(f"   채널: {video['snippet']['channelTitle']}")

        print("\n✅ YouTube API 테스트 성공!")
        return True

    except Exception as e:
        print(f"\n❌ YouTube API 테스트 실패: {e}")
        return False


def main():
    """메인 함수"""
    print("\n" + "="*60)
    print("🎓 AI Learning Agent - API 연결 테스트")
    print("="*60)

    results = {
        "OpenAI": test_openai_api(),
        "Notion": test_notion_api(),
        "YouTube": test_youtube_api()
    }

    # 결과 요약
    print("\n" + "="*60)
    print("📊 테스트 결과 요약")
    print("="*60 + "\n")

    for api_name, result in results.items():
        if result is True:
            status = "✅ 성공"
        elif result is False:
            status = "❌ 실패"
        else:
            status = "⏭️  건너뜀"
        print(f"  {api_name} API: {status}")

    # 필수 API 확인
    required_passed = results["OpenAI"] and results["Notion"]

    print("\n" + "="*60)
    if required_passed:
        print("🎉 모든 필수 API 테스트를 통과했습니다!")
        print("="*60 + "\n")
        print("다음 단계:")
        print("  - Phase 2: MCP 클라이언트 구현")
        print("  - docs/DEVELOPMENT.md 참조\n")
        sys.exit(0)
    else:
        print("⚠️  일부 필수 API 테스트가 실패했습니다.")
        print("="*60 + "\n")
        print("문제 해결:")
        print("  - docs/API_SETUP.md - API 키 발급 가이드")
        print("  - docs/TROUBLESHOOTING.md - 문제 해결 가이드")
        print("  - config/settings.py - 환경 변수 확인\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
