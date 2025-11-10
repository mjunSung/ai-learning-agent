# -*- coding: utf-8 -*-
"""
Learning Workflows

High-level workflows that automate complete learning processes.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
from src.agent.core import LearningAgent
from src.storage.database import DatabaseManager
from src.storage.vector_store import VectorStore
from config.settings import settings


class LearningWorkflow:
    """
    High-level learning workflow automation

    Orchestrates the complete learning process:
    1. Topic research
    2. Video recommendation
    3. Content extraction
    4. Note creation
    5. Review scheduling
    """

    def __init__(
        self,
        agent: Optional[LearningAgent] = None,
        db_manager: Optional[DatabaseManager] = None,
        vector_store: Optional[VectorStore] = None
    ):
        """
        Initialize LearningWorkflow

        Args:
            agent: Learning agent instance
            db_manager: Database manager
            vector_store: Vector store
        """
        self.agent = agent or LearningAgent()
        self.db_manager = db_manager or DatabaseManager()
        self.vector_store = vector_store or VectorStore()

    def learn_topic(
        self,
        topic: str,
        difficulty: str = "Intermediate",
        language: str = "ko"
    ) -> Dict[str, Any]:
        """
        Complete workflow to learn a new topic

        Args:
            topic: Topic to learn (e.g., "Python decorators")
            difficulty: Difficulty level (Beginner, Intermediate, Advanced)
            language: Preferred language for content

        Returns:
            Learning session summary
        """
        print(f"\n{'='*60}")
        print(f"Starting learning session: {topic}")
        print(f"{'='*60}\n")

        summary = {
            "topic": topic,
            "difficulty": difficulty,
            "started_at": datetime.now().isoformat(),
            "steps_completed": []
        }

        try:
            # Step 1: Create learning record in database
            print("Step 1: Creating learning record...")
            learning_record = self.db_manager.create_learning_record(
                topic=topic,
                difficulty=difficulty
            )
            summary["learning_record_id"] = learning_record.id
            summary["steps_completed"].append("database_record_created")

            # Step 2: Search for YouTube videos
            print(f"\nStep 2: Searching YouTube for '{topic}'...")
            search_prompt = f"Search YouTube for educational videos about '{topic}' suitable for {difficulty} level. Find the top 5 most relevant and popular videos."

            self.agent.start()
            search_response = self.agent.chat(search_prompt)
            print(f"Search results:\n{search_response}")
            summary["search_results"] = search_response
            summary["steps_completed"].append("youtube_search_completed")

            # Step 3: Extract video_id from search results (will be selected by user in UI)
            print("\nStep 3: Extracting video information...")
            extract_prompt = f"From the search results, extract all video_ids and titles as a JSON list. Format: [{{\"video_id\": \"...\", \"title\": \"...\", \"channel\": \"...\", \"views\": ...}}]"
            extraction_response = self.agent.chat(extract_prompt)
            summary["video_list"] = extraction_response
            summary["steps_completed"].append("video_info_extracted")

            # Step 4: Extract transcript
            print("\nStep 4: Extracting video transcript...")
            # This will be done through agent's tool calling
            transcript_prompt = f"Get the transcript for the selected video. If Korean subtitles are available, use 'ko', otherwise use 'en'."
            transcript_response = self.agent.chat(transcript_prompt)
            summary["steps_completed"].append("transcript_extracted")

            # Step 5: Generate learning note
            print("\nStep 5: Generating structured learning note...")
            note_prompt = f"""Based on the video transcript, create a comprehensive learning note about '{topic}' in Notion with the following structure:

# {topic}

## Overview
Brief introduction to the topic

## Key Concepts
- Main concept 1
- Main concept 2
- Main concept 3

## Detailed Explanation
In-depth explanation with examples

## Practice Recommendations
How to practice and apply this knowledge

## Resources
- Video link
- Additional resources

Please use Korean if the topic was in Korean, otherwise use English."""

            note_response = self.agent.chat(note_prompt)
            summary["steps_completed"].append("notion_note_created")

            # Step 6: Store embeddings for semantic search
            print("\nStep 6: Creating embeddings for semantic search...")
            # Extract the transcript from conversation history
            transcript_text = self._extract_transcript_from_history()
            if transcript_text:
                content_id = f"learning_{learning_record.id}_transcript"
                self.vector_store.add_content(
                    content_id=content_id,
                    text=transcript_text[:5000],  # Limit size
                    metadata={
                        "type": "transcript",
                        "topic": topic,
                        "learning_record_id": learning_record.id,
                        "difficulty": difficulty
                    }
                )
                summary["steps_completed"].append("embeddings_created")

            # Step 7: Schedule reviews
            print("\nStep 7: Scheduling review sessions...")
            review_schedules = self.db_manager.create_review_schedules(
                learning_record_id=learning_record.id
            )
            summary["review_dates"] = [
                schedule.review_date.isoformat()
                for schedule in review_schedules
            ]
            summary["steps_completed"].append("reviews_scheduled")

            # Final summary
            summary["completed_at"] = datetime.now().isoformat()
            summary["status"] = "success"

            print(f"\n{'='*60}")
            print("Learning session completed successfully!")
            print(f"{'='*60}\n")
            print(f"Learning Record ID: {learning_record.id}")
            print(f"Review scheduled for: {len(review_schedules)} sessions")
            print(f"Next review: {review_schedules[0].review_date.strftime('%Y-%m-%d')}")

            self.agent.stop()
            return summary

        except Exception as e:
            print(f"\nError during learning workflow: {e}")
            summary["status"] = "failed"
            summary["error"] = str(e)
            self.agent.stop()
            return summary

    def review_topic(self, learning_record_id: int) -> str:
        """
        Review a previously learned topic

        Args:
            learning_record_id: Learning record ID

        Returns:
            Review summary
        """
        print(f"\n{'='*60}")
        print(f"Starting review session: Record #{learning_record_id}")
        print(f"{'='*60}\n")

        # Get learning record
        learning_record = self.db_manager.get_learning_record(learning_record_id)
        if not learning_record:
            return f"Learning record #{learning_record_id} not found"

        # Search related content in vector store
        print(f"Reviewing topic: {learning_record.topic}")
        search_results = self.vector_store.search(
            query=learning_record.topic,
            n_results=3,
            filter_metadata={"learning_record_id": learning_record_id}
        )

        # Generate review questions
        self.agent.start()
        review_prompt = f"""Based on the topic '{learning_record.topic}' that the user learned before, create 3 review questions to test their understanding.

Include:
1. A conceptual question
2. A practical application question
3. An advanced question

Format as a quiz."""

        review_response = self.agent.chat(review_prompt)
        self.agent.stop()

        return review_response

    def get_today_reviews(self) -> List[Dict[str, Any]]:
        """
        Get topics scheduled for review today

        Returns:
            List of review items
        """
        today_reviews = self.db_manager.get_today_reviews()

        review_items = []
        for schedule in today_reviews:
            learning_record = schedule.learning_record
            review_items.append({
                "schedule_id": schedule.id,
                "learning_record_id": learning_record.id,
                "topic": learning_record.topic,
                "difficulty": learning_record.difficulty,
                "review_number": schedule.review_number,
                "created_at": learning_record.created_at.isoformat()
            })

        return review_items

    def process_selected_video(
        self,
        learning_record_id: int,
        video_id: str,
        video_title: str,
        language: str = "ko"
    ) -> Dict[str, Any]:
        """
        Process a selected video: extract transcript and create Notion note

        Args:
            learning_record_id: Learning record ID
            video_id: YouTube video ID
            video_title: Video title
            language: Transcript language

        Returns:
            Processing result summary
        """
        summary = {
            "video_id": video_id,
            "video_title": video_title,
            "steps_completed": []
        }

        try:
            # Step 1: Extract transcript using YouTube client directly
            print(f"\nExtracting transcript for: {video_title}")
            from src.mcp.youtube_client import get_youtube_client

            youtube_client = get_youtube_client()
            transcript = youtube_client.get_transcript(video_id, language=language)

            if not transcript:
                summary["status"] = "failed"
                summary["error"] = "Failed to extract transcript"
                return summary

            print(f"Transcript extracted: {len(transcript)} characters")
            summary["transcript_length"] = len(transcript)
            summary["steps_completed"].append("transcript_extracted")

            # Step 2: Generate comprehensive summary using AI
            print("\nGenerating detailed summary...")
            self.agent.start()

            # Enhanced prompt for more detailed summary
            summary_prompt = f"""Based on the following video transcript about '{video_title}', create a comprehensive and detailed learning note in Korean with the following structure:

# {video_title}

## 개요 (Overview)
영상의 주요 내용을 2-3 문장으로 요약

## 핵심 개념 (Key Concepts)
- 주요 개념 1: 상세한 설명
- 주요 개념 2: 상세한 설명
- 주요 개념 3: 상세한 설명
(최소 5개 이상의 핵심 개념 포함)

## 상세 설명 (Detailed Explanation)
각 개념에 대한 심도 있는 설명과 예시를 포함하여 최소 5-10 문단으로 작성.
실제 예제 코드나 구체적인 사례가 있다면 반드시 포함.

## 실습 권장사항 (Practice Recommendations)
이 내용을 실제로 연습하고 적용하는 방법 3-5가지

## 추가 학습 자료 (Additional Resources)
- 영상 링크: https://www.youtube.com/watch?v={video_id}
- 관련 키워드 및 추천 검색어

Transcript:
{transcript[:8000]}

IMPORTANT: Make the summary as detailed and comprehensive as possible. Include specific examples, code snippets, and practical explanations from the transcript."""

            summary_response = self.agent.chat(summary_prompt)
            summary["summary"] = summary_response
            summary["steps_completed"].append("summary_generated")

            # Step 3: Create Notion page using direct API
            print("\nCreating Notion page...")
            from src.mcp.notion_client import get_notion_client
            from config.settings import settings

            notion_client = get_notion_client()

            page_id = notion_client.create_page(
                parent_id=settings.NOTION_PARENT_PAGE_ID,
                title=video_title,
                content=summary_response
            )

            if page_id:
                print(f"✅ Notion page created: {page_id}")
                notion_url = f"https://notion.so/{page_id.replace('-', '')}"
                summary["notion_page_id"] = page_id
                summary["notion_page_url"] = notion_url
                summary["steps_completed"].append("notion_page_created")

                # Update learning record with Notion info
                learning_record = self.db_manager.get_learning_record(learning_record_id)
                if learning_record:
                    learning_record.notion_page_id = page_id
                    learning_record.notion_page_url = notion_url
                    self.db_manager.session.commit()
            else:
                print("❌ Failed to create Notion page")
                summary["steps_completed"].append("notion_page_failed")

            # Step 4: Store video record in database
            print("\nStoring video record...")
            self.db_manager.add_video_record(
                learning_record_id=learning_record_id,
                video_id=video_id,
                title=video_title,
                url=f"https://www.youtube.com/watch?v={video_id}",
                transcript=transcript[:5000],  # Store first 5000 chars
                summary=summary_response[:2000]  # Store first 2000 chars
            )
            summary["steps_completed"].append("video_record_saved")

            # Step 5: Create embeddings for semantic search
            print("\nCreating embeddings...")
            content_id = f"learning_{learning_record_id}_video_{video_id}"
            self.vector_store.add_content(
                content_id=content_id,
                text=transcript[:5000],
                metadata={
                    "type": "transcript",
                    "video_id": video_id,
                    "video_title": video_title,
                    "learning_record_id": learning_record_id
                }
            )
            summary["steps_completed"].append("embeddings_created")

            self.agent.stop()
            summary["status"] = "success"
            print("\n✅ Video processing completed successfully!")

            return summary

        except Exception as e:
            print(f"\n❌ Error processing video: {e}")
            summary["status"] = "failed"
            summary["error"] = str(e)
            self.agent.stop()
            return summary

    def _extract_transcript_from_history(self) -> Optional[str]:
        """
        Extract transcript text from agent's conversation history

        Returns:
            Transcript text or None
        """
        # Look through messages for transcript content
        for message in reversed(self.agent.messages):
            if message.get("role") == "tool":
                content = message.get("content", "")
                # Check if this looks like a transcript
                if len(content) > 500:  # Transcripts are usually long
                    return content

        return None


if __name__ == "__main__":
    """Test code"""
    print("\n" + "="*60)
    print("Learning Workflow Test")
    print("="*60 + "\n")

    workflow = LearningWorkflow()

    # Test: Learn a new topic
    print("Test 1: Learn a new topic")
    result = workflow.learn_topic(
        topic="Python list comprehensions",
        difficulty="Beginner"
    )
    print(f"\nResult: {result}\n")

    # Test: Get today's reviews
    print("\nTest 2: Get today's reviews")
    reviews = workflow.get_today_reviews()
    print(f"Reviews scheduled for today: {len(reviews)}")
    for review in reviews:
        print(f"  - {review['topic']} (Review #{review['review_number']})")

    print("\nTest completed!")
