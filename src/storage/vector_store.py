"""
ChromaDB Vector Store 래퍼

학습 내용의 임베딩 벡터를 저장하고 의미 기반 검색을 수행합니다.
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
from openai import OpenAI
from config.settings import settings


class VectorStore:
    """ChromaDB 기반 벡터 저장소"""

    def __init__(self):
        """VectorStore 초기화"""
        # ChromaDB 클라이언트 생성
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIRECTORY,
            settings=Settings(anonymized_telemetry=False)
        )

        # OpenAI 클라이언트 (임베딩 생성용)
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

        # 컬렉션 생성 또는 가져오기
        self.collection = self.client.get_or_create_collection(
            name="learning_contents",
            metadata={"description": "학습 내용 임베딩 저장소"}
        )

        print(f"✅ VectorStore 초기화 완료 (컬렉션: {self.collection.name})")

    def _create_embedding(self, text: str) -> List[float]:
        """
        OpenAI Embedding API로 텍스트 임베딩 생성

        Args:
            text: 임베딩할 텍스트

        Returns:
            임베딩 벡터 (1536차원)
        """
        response = self.openai_client.embeddings.create(
            model=settings.OPENAI_EMBEDDING_MODEL,
            input=text
        )
        return response.data[0].embedding

    def add_content(
        self,
        content_id: str,
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        학습 내용 추가

        Args:
            content_id: 고유 ID (예: "video_abc123_chunk_1")
            text: 학습 내용 텍스트
            metadata: 메타데이터 (topic, video_id, timestamp 등)
        """
        # 임베딩 생성
        embedding = self._create_embedding(text)

        # ChromaDB에 저장
        self.collection.add(
            ids=[content_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata or {}]
        )

        print(f"✅ 콘텐츠 추가: {content_id}")

    def add_batch(
        self,
        content_ids: List[str],
        texts: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """
        여러 콘텐츠 배치 추가 (효율적)

        Args:
            content_ids: 고유 ID 목록
            texts: 텍스트 목록
            metadatas: 메타데이터 목록
        """
        # 배치 임베딩 생성
        response = self.openai_client.embeddings.create(
            model=settings.OPENAI_EMBEDDING_MODEL,
            input=texts
        )
        embeddings = [item.embedding for item in response.data]

        # ChromaDB에 저장
        self.collection.add(
            ids=content_ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas or [{} for _ in texts]
        )

        print(f"✅ {len(content_ids)}개 콘텐츠 배치 추가 완료")

    def search(
        self,
        query: str,
        n_results: int = 3,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        의미 기반 검색

        Args:
            query: 검색 쿼리
            n_results: 반환할 결과 개수
            filter_metadata: 메타데이터 필터 (예: {"topic": "React"})

        Returns:
            검색 결과 목록
            [
                {
                    "id": "video_abc123_chunk_1",
                    "text": "React Hooks는...",
                    "metadata": {"topic": "React", "video_id": "abc123"},
                    "distance": 0.234
                },
                ...
            ]
        """
        # 쿼리 임베딩 생성
        query_embedding = self._create_embedding(query)

        # 검색 수행
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata
        )

        # 결과 포맷팅
        formatted_results = []
        for i in range(len(results['ids'][0])):
            formatted_results.append({
                "id": results['ids'][0][i],
                "text": results['documents'][0][i],
                "metadata": results['metadatas'][0][i],
                "distance": results['distances'][0][i] if 'distances' in results else None
            })

        return formatted_results

    def delete_by_id(self, content_id: str) -> None:
        """
        ID로 콘텐츠 삭제

        Args:
            content_id: 삭제할 콘텐츠 ID
        """
        self.collection.delete(ids=[content_id])
        print(f"✅ 콘텐츠 삭제: {content_id}")

    def delete_by_filter(self, filter_metadata: Dict[str, Any]) -> None:
        """
        메타데이터 필터로 콘텐츠 삭제

        Args:
            filter_metadata: 필터 (예: {"topic": "React"})
        """
        self.collection.delete(where=filter_metadata)
        print(f"✅ 필터 조건으로 콘텐츠 삭제: {filter_metadata}")

    def get_collection_count(self) -> int:
        """
        저장된 콘텐츠 개수 반환

        Returns:
            콘텐츠 개수
        """
        return self.collection.count()

    def clear_all(self) -> None:
        """모든 콘텐츠 삭제 (주의!)"""
        # 컬렉션 삭제 후 재생성
        self.client.delete_collection(name="learning_contents")
        self.collection = self.client.get_or_create_collection(
            name="learning_contents",
            metadata={"description": "학습 내용 임베딩 저장소"}
        )
        print("⚠️  모든 콘텐츠가 삭제되었습니다")


# 싱글톤 인스턴스
_vector_store_instance = None


def get_vector_store() -> VectorStore:
    """
    VectorStore 싱글톤 인스턴스 반환

    Returns:
        VectorStore 인스턴스
    """
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = VectorStore()
    return _vector_store_instance


if __name__ == "__main__":
    """테스트 코드"""
    # VectorStore 테스트
    vs = get_vector_store()

    print(f"\n현재 저장된 콘텐츠 수: {vs.get_collection_count()}")

    # 테스트 데이터 추가
    vs.add_content(
        content_id="test_1",
        text="React Hooks는 함수형 컴포넌트에서 상태와 생명주기 기능을 사용할 수 있게 합니다.",
        metadata={"topic": "React", "type": "test"}
    )

    # 검색 테스트
    results = vs.search("React에서 상태 관리하는 방법", n_results=1)
    print(f"\n검색 결과:")
    for result in results:
        print(f"  - {result['text'][:50]}...")
        print(f"    Distance: {result['distance']}")

    # 테스트 데이터 삭제
    vs.delete_by_filter({"type": "test"})
    print(f"\n최종 콘텐츠 수: {vs.get_collection_count()}")
