"""
SQLite 데이터베이스 래퍼

학습 기록, 영상 정보, 복습 일정을 관리합니다.
"""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from config.settings import settings
from src.storage.models import (
    create_db_engine,
    get_session,
    LearningRecord,
    VideoRecord,
    ReviewSchedule
)


class DatabaseManager:
    """SQLite 데이터베이스 관리자"""

    def __init__(self):
        """DatabaseManager 초기화"""
        self.engine = create_db_engine(settings.SQLITE_DB_PATH)
        self.session: Session = get_session(self.engine)
        print(f"✅ DatabaseManager 초기화 완료: {settings.SQLITE_DB_PATH}")

    def close(self):
        """세션 종료"""
        self.session.close()

    # =====================================================
    # Learning Record 관련 메서드
    # =====================================================

    def create_learning_record(
        self,
        topic: str,
        notion_page_url: Optional[str] = None,
        notion_page_id: Optional[str] = None,
        difficulty: Optional[str] = None
    ) -> LearningRecord:
        """
        새 학습 기록 생성

        Args:
            topic: 학습 주제
            notion_page_url: Notion 페이지 URL
            notion_page_id: Notion 페이지 ID
            difficulty: 난이도 (Beginner, Intermediate, Advanced)

        Returns:
            생성된 LearningRecord
        """
        record = LearningRecord(
            topic=topic,
            notion_page_url=notion_page_url,
            notion_page_id=notion_page_id,
            difficulty=difficulty
        )
        self.session.add(record)
        self.session.commit()
        print(f"✅ 학습 기록 생성: {topic} (ID: {record.id})")
        return record

    def get_learning_record(self, record_id: int) -> Optional[LearningRecord]:
        """
        ID로 학습 기록 조회

        Args:
            record_id: 학습 기록 ID

        Returns:
            LearningRecord 또는 None
        """
        return self.session.query(LearningRecord).filter_by(id=record_id).first()

    def get_all_learning_records(self, limit: int = 100) -> List[LearningRecord]:
        """
        모든 학습 기록 조회 (최신순)

        Args:
            limit: 최대 개수

        Returns:
            LearningRecord 목록
        """
        return self.session.query(LearningRecord)\
            .order_by(LearningRecord.created_at.desc())\
            .limit(limit)\
            .all()

    def search_learning_records_by_topic(self, keyword: str) -> List[LearningRecord]:
        """
        주제로 학습 기록 검색

        Args:
            keyword: 검색 키워드

        Returns:
            LearningRecord 목록
        """
        return self.session.query(LearningRecord)\
            .filter(LearningRecord.topic.like(f"%{keyword}%"))\
            .order_by(LearningRecord.created_at.desc())\
            .all()

    # =====================================================
    # Video Record 관련 메서드
    # =====================================================

    def add_video_record(
        self,
        learning_record_id: int,
        video_id: str,
        title: str,
        url: str,
        channel_name: Optional[str] = None,
        views: Optional[int] = None,
        rating: Optional[float] = None,
        duration: Optional[str] = None,
        transcript: Optional[str] = None,
        summary: Optional[str] = None
    ) -> VideoRecord:
        """
        영상 기록 추가

        Args:
            learning_record_id: 연결된 학습 기록 ID
            video_id: YouTube 영상 ID
            title: 영상 제목
            url: 영상 URL
            기타 메타데이터...

        Returns:
            생성된 VideoRecord
        """
        video = VideoRecord(
            learning_record_id=learning_record_id,
            video_id=video_id,
            title=title,
            url=url,
            channel_name=channel_name,
            views=views,
            rating=rating,
            duration=duration,
            transcript=transcript,
            summary=summary
        )
        self.session.add(video)
        self.session.commit()
        print(f"✅ 영상 기록 추가: {title[:30]}... (ID: {video.id})")
        return video

    def get_videos_by_learning_record(self, learning_record_id: int) -> List[VideoRecord]:
        """
        특정 학습 기록의 모든 영상 조회

        Args:
            learning_record_id: 학습 기록 ID

        Returns:
            VideoRecord 목록
        """
        return self.session.query(VideoRecord)\
            .filter_by(learning_record_id=learning_record_id)\
            .all()

    def get_video_by_video_id(self, video_id: str) -> Optional[VideoRecord]:
        """
        YouTube 영상 ID로 조회

        Args:
            video_id: YouTube 영상 ID

        Returns:
            VideoRecord 또는 None
        """
        return self.session.query(VideoRecord).filter_by(video_id=video_id).first()

    # =====================================================
    # Review Schedule 관련 메서드
    # =====================================================

    def create_review_schedules(
        self,
        learning_record_id: int,
        intervals_days: List[int] = None
    ) -> List[ReviewSchedule]:
        """
        복습 일정 생성 (에빙하우스 망각곡선 기반)

        Args:
            learning_record_id: 학습 기록 ID
            intervals_days: 복습 간격 (일) [1, 3, 7, 14, 30]

        Returns:
            생성된 ReviewSchedule 목록
        """
        if intervals_days is None:
            intervals_days = settings.REVIEW_INTERVALS

        schedules = []
        base_date = datetime.now()

        for idx, days in enumerate(intervals_days, start=1):
            review_date = base_date + timedelta(days=days)
            schedule = ReviewSchedule(
                learning_record_id=learning_record_id,
                review_number=idx,
                review_date=review_date
            )
            self.session.add(schedule)
            schedules.append(schedule)

        self.session.commit()
        print(f"✅ 복습 일정 {len(schedules)}개 생성: {intervals_days}일 후")
        return schedules

    def get_upcoming_reviews(self, days_ahead: int = 7) -> List[ReviewSchedule]:
        """
        다가오는 복습 일정 조회

        Args:
            days_ahead: 며칠 후까지 조회

        Returns:
            ReviewSchedule 목록
        """
        end_date = datetime.now() + timedelta(days=days_ahead)
        return self.session.query(ReviewSchedule)\
            .filter(ReviewSchedule.completed == False)\
            .filter(ReviewSchedule.review_date <= end_date)\
            .order_by(ReviewSchedule.review_date)\
            .all()

    def get_today_reviews(self) -> List[ReviewSchedule]:
        """
        오늘 복습할 항목 조회

        Returns:
            ReviewSchedule 목록
        """
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)

        return self.session.query(ReviewSchedule)\
            .filter(ReviewSchedule.completed == False)\
            .filter(ReviewSchedule.review_date >= today_start)\
            .filter(ReviewSchedule.review_date < today_end)\
            .all()

    def get_review_schedules_by_learning_record(self, learning_record_id: int) -> List[ReviewSchedule]:
        """
        특정 학습 기록의 모든 복습 일정 조회

        Args:
            learning_record_id: 학습 기록 ID

        Returns:
            ReviewSchedule 목록
        """
        return self.session.query(ReviewSchedule)\
            .filter_by(learning_record_id=learning_record_id)\
            .order_by(ReviewSchedule.review_number)\
            .all()

    def mark_review_completed(
        self,
        schedule_id: int,
        notes: Optional[str] = None
    ) -> ReviewSchedule:
        """
        복습 완료 표시

        Args:
            schedule_id: 복습 일정 ID
            notes: 복습 메모

        Returns:
            업데이트된 ReviewSchedule
        """
        schedule = self.session.query(ReviewSchedule).filter_by(id=schedule_id).first()
        if schedule:
            schedule.completed = True
            schedule.completed_at = datetime.now()
            if notes:
                schedule.notes = notes
            self.session.commit()
            print(f"✅ 복습 완료: {schedule.review_number}차 (ID: {schedule_id})")
        return schedule

    # =====================================================
    # 통계 및 분석
    # =====================================================

    def get_learning_stats(self, days: int = 30) -> Dict[str, Any]:
        """
        학습 통계 조회

        Args:
            days: 최근 며칠 동안의 통계

        Returns:
            통계 딕셔너리
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        # 최근 학습 기록 수
        total_records = self.session.query(LearningRecord)\
            .filter(LearningRecord.created_at >= cutoff_date)\
            .count()

        # 최근 시청한 영상 수
        total_videos = self.session.query(VideoRecord)\
            .filter(VideoRecord.created_at >= cutoff_date)\
            .count()

        # 완료한 복습 수
        completed_reviews = self.session.query(ReviewSchedule)\
            .filter(ReviewSchedule.completed == True)\
            .filter(ReviewSchedule.completed_at >= cutoff_date)\
            .count()

        # 예정된 복습 수
        pending_reviews = self.session.query(ReviewSchedule)\
            .filter(ReviewSchedule.completed == False)\
            .count()

        return {
            "period_days": days,
            "total_learning_records": total_records,
            "total_videos_watched": total_videos,
            "completed_reviews": completed_reviews,
            "pending_reviews": pending_reviews
        }


# 싱글톤 인스턴스
_db_manager_instance = None


def get_db_manager() -> DatabaseManager:
    """
    DatabaseManager 싱글톤 인스턴스 반환

    Returns:
        DatabaseManager 인스턴스
    """
    global _db_manager_instance
    if _db_manager_instance is None:
        _db_manager_instance = DatabaseManager()
    return _db_manager_instance


if __name__ == "__main__":
    """테스트 코드"""
    db = get_db_manager()

    # 1. 학습 기록 생성
    print("\n1️⃣ 학습 기록 생성 테스트")
    record = db.create_learning_record(
        topic="Python 데코레이터",
        difficulty="Intermediate"
    )

    # 2. 영상 추가
    print("\n2️⃣ 영상 추가 테스트")
    video = db.add_video_record(
        learning_record_id=record.id,
        video_id="test123",
        title="Python 데코레이터 완벽 가이드",
        url="https://youtube.com/watch?v=test123",
        views=50000,
        duration="15:30"
    )

    # 3. 복습 일정 생성
    print("\n3️⃣ 복습 일정 생성 테스트")
    schedules = db.create_review_schedules(record.id)

    # 4. 통계 조회
    print("\n4️⃣ 통계 조회 테스트")
    stats = db.get_learning_stats()
    print(f"통계:")
    for key, value in stats.items():
        print(f"  - {key}: {value}")

    # 5. 오늘 복습할 항목
    print("\n5️⃣ 오늘 복습 조회 테스트")
    today_reviews = db.get_today_reviews()
    print(f"오늘 복습할 항목: {len(today_reviews)}개")

    db.close()
    print("\n✅ 모든 테스트 완료!")
