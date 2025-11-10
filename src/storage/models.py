"""
SQLite 데이터베이스 모델 정의

학습 기록, 영상 정보, 복습 일정을 저장하는 테이블 스키마
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Float, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()


class LearningRecord(Base):
    """학습 기록 테이블"""
    __tablename__ = "learning_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    topic = Column(String(200), nullable=False, index=True)
    notion_page_url = Column(Text, nullable=True)
    notion_page_id = Column(String(100), nullable=True)
    difficulty = Column(String(20), nullable=True)  # Beginner, Intermediate, Advanced
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    videos = relationship("VideoRecord", back_populates="learning_record", cascade="all, delete-orphan")
    reviews = relationship("ReviewSchedule", back_populates="learning_record", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<LearningRecord(id={self.id}, topic='{self.topic}', difficulty='{self.difficulty}')>"


class VideoRecord(Base):
    """추천 영상 기록 테이블"""
    __tablename__ = "video_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    learning_record_id = Column(Integer, ForeignKey("learning_records.id"), nullable=False)
    video_id = Column(String(50), nullable=False, unique=True, index=True)
    title = Column(String(500), nullable=False)
    url = Column(Text, nullable=False)
    channel_name = Column(String(200), nullable=True)
    views = Column(Integer, nullable=True)
    rating = Column(Float, nullable=True)
    duration = Column(String(20), nullable=True)  # "2:30:00" 형식
    transcript = Column(Text, nullable=True)  # 영상 자막 전체
    summary = Column(Text, nullable=True)  # GPT 요약
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    learning_record = relationship("LearningRecord", back_populates="videos")

    def __repr__(self):
        return f"<VideoRecord(id={self.id}, title='{self.title[:30]}...', video_id='{self.video_id}')>"


class ReviewSchedule(Base):
    """복습 일정 테이블"""
    __tablename__ = "review_schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    learning_record_id = Column(Integer, ForeignKey("learning_records.id"), nullable=False)
    review_number = Column(Integer, nullable=False)  # 1차, 2차, 3차, ...
    review_date = Column(DateTime, nullable=False, index=True)
    completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)  # 복습 시 메모
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    learning_record = relationship("LearningRecord", back_populates="reviews")

    def __repr__(self):
        status = "✅" if self.completed else "⏳"
        return f"<ReviewSchedule(id={self.id}, {status} {self.review_number}차 복습, date={self.review_date.date()})>"


# 데이터베이스 엔진 및 세션 팩토리 생성 함수
def create_db_engine(db_path: str):
    """
    SQLite 데이터베이스 엔진 생성

    Args:
        db_path: 데이터베이스 파일 경로

    Returns:
        SQLAlchemy Engine
    """
    engine = create_engine(f"sqlite:///{db_path}", echo=False)
    return engine


def create_tables(engine):
    """
    모든 테이블 생성

    Args:
        engine: SQLAlchemy Engine
    """
    Base.metadata.create_all(engine)
    print("✅ 데이터베이스 테이블 생성 완료")
    print(f"   - {LearningRecord.__tablename__}")
    print(f"   - {VideoRecord.__tablename__}")
    print(f"   - {ReviewSchedule.__tablename__}")


def get_session(engine):
    """
    데이터베이스 세션 생성

    Args:
        engine: SQLAlchemy Engine

    Returns:
        SQLAlchemy Session
    """
    Session = sessionmaker(bind=engine)
    return Session()
