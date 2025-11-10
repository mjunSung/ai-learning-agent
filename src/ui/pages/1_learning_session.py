# -*- coding: utf-8 -*-
"""
Learning Session Page

Interactive page for starting new learning sessions with video selection.
"""

import streamlit as st
import sys
import json
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agent.workflows import LearningWorkflow
from src.storage.database import get_db_manager
from src.mcp.manager import MCPManager

st.set_page_config(
    page_title="Learning Session - AI Learning Agent",
    page_icon="📚",
    layout="wide"
)

# Initialize session state
if 'mcp_manager' not in st.session_state:
    st.session_state.mcp_manager = MCPManager()

if 'workflow' not in st.session_state:
    st.session_state.workflow = LearningWorkflow()
    st.session_state.workflow.agent.mcp_manager = st.session_state.mcp_manager

if 'db_manager' not in st.session_state:
    st.session_state.db_manager = get_db_manager()

if 'search_phase' not in st.session_state:
    st.session_state.search_phase = "input"  # input, searching, video_selection, processing, completed

if 'video_results' not in st.session_state:
    st.session_state.video_results = []

if 'learning_record_id' not in st.session_state:
    st.session_state.learning_record_id = None

if 'processing_result' not in st.session_state:
    st.session_state.processing_result = None


def extract_videos_from_response(response: str):
    """Extract video information from AI response"""
    # Try to find JSON in the response
    try:
        # Look for JSON array pattern
        import re
        json_match = re.search(r'\[.*?\]', response, re.DOTALL)
        if json_match:
            videos = json.loads(json_match.group())
            return videos
    except:
        pass

    return []


def main():
    st.title("📚 Learning Session")
    st.markdown("Start a new learning journey on any topic!")

    # Tabs
    tab1, tab2 = st.tabs(["🆕 New Learning Session", "📜 Recent Sessions"])

    with tab1:
        if st.session_state.search_phase == "input":
            # Phase 1: Topic Input
            st.markdown("### Start Learning")

            topic = st.text_input(
                "What do you want to learn?",
                placeholder="e.g., Python decorators, React hooks, AI Agents",
                help="Enter any topic you want to learn about",
                key="topic_input"
            )

            col1, col2 = st.columns(2)
            with col1:
                difficulty = st.selectbox(
                    "Difficulty Level",
                    ["Beginner", "Intermediate", "Advanced"],
                    index=1,
                    key="difficulty_select"
                )
            with col2:
                language = st.selectbox(
                    "Preferred Language",
                    ["ko", "en"],
                    format_func=lambda x: "Korean (한국어)" if x == "ko" else "English",
                    key="language_select"
                )

            if st.button("🔍 Search Videos", type="primary"):
                if topic:
                    st.session_state.search_phase = "searching"
                    st.session_state.current_topic = topic
                    st.session_state.current_difficulty = difficulty
                    st.session_state.current_language = language
                    st.rerun()
                else:
                    st.warning("Please enter a topic first!")

        elif st.session_state.search_phase == "searching":
            # Phase 2: Searching for videos
            st.markdown("### 🔍 Searching for Videos...")

            with st.spinner("AI is searching for the best videos..."):
                try:
                    workflow = st.session_state.workflow
                    db_manager = st.session_state.db_manager

                    # Create learning record
                    learning_record = db_manager.create_learning_record(
                        topic=st.session_state.current_topic,
                        difficulty=st.session_state.current_difficulty
                    )
                    st.session_state.learning_record_id = learning_record.id

                    # Start MCP servers
                    workflow.agent.start()

                    # Search for videos
                    search_prompt = f"Search YouTube for educational videos about '{st.session_state.current_topic}' suitable for {st.session_state.current_difficulty} level. Find the top 5 most relevant and popular videos."

                    response = workflow.agent.chat(search_prompt)

                    # Extract video information
                    extract_prompt = "From the search results, extract all video_ids, titles, channels, and view counts as a JSON array. Format: [{\"video_id\": \"...\", \"title\": \"...\", \"channel\": \"...\", \"views\": ...}]. Return ONLY the JSON array, nothing else."

                    extraction_response = workflow.agent.chat(extract_prompt)

                    # Parse videos
                    videos = extract_videos_from_response(extraction_response)

                    if videos:
                        st.session_state.video_results = videos
                        st.session_state.search_phase = "video_selection"
                    else:
                        # Fallback: Use the text response directly
                        st.session_state.search_response = response
                        st.session_state.video_results = []
                        st.session_state.search_phase = "video_selection"

                    st.rerun()

                except Exception as e:
                    st.error(f"Error during search: {str(e)}")
                    st.session_state.search_phase = "input"

        elif st.session_state.search_phase == "video_selection":
            # Phase 3: Video Selection
            st.markdown("### 🎬 Select a Video")
            st.markdown("Choose the video you want to learn from:")

            if st.session_state.video_results:
                # Display videos as cards
                for idx, video in enumerate(st.session_state.video_results):
                    with st.container():
                        col1, col2 = st.columns([3, 1])

                        with col1:
                            st.markdown(f"#### {idx + 1}. {video.get('title', 'Unknown Title')}")
                            st.markdown(f"**Channel:** {video.get('channel', 'Unknown')}")
                            if 'views' in video:
                                st.markdown(f"**Views:** {video['views']:,}")
                            if 'video_id' in video:
                                st.markdown(f"**URL:** https://www.youtube.com/watch?v={video['video_id']}")

                        with col2:
                            if st.button(f"Select", key=f"select_{idx}"):
                                st.session_state.selected_video = video
                                st.session_state.search_phase = "processing"
                                st.rerun()

                        st.markdown("---")
            else:
                # Fallback: Show text response and manual input
                if hasattr(st.session_state, 'search_response'):
                    st.markdown("### Search Results:")
                    st.markdown(st.session_state.search_response)

                st.markdown("### Manual Video Selection")
                st.info("Couldn't parse video list automatically. Please enter video details manually:")

                video_id = st.text_input("YouTube Video ID", placeholder="e.g., dQw4w9WgXcQ")
                video_title = st.text_input("Video Title", placeholder="e.g., AI Agents Tutorial")

                if st.button("Process This Video"):
                    if video_id and video_title:
                        st.session_state.selected_video = {
                            "video_id": video_id,
                            "title": video_title
                        }
                        st.session_state.search_phase = "processing"
                        st.rerun()
                    else:
                        st.warning("Please enter both video ID and title!")

            # Back button
            if st.button("⬅️ Back to Search"):
                st.session_state.search_phase = "input"
                st.rerun()

        elif st.session_state.search_phase == "processing":
            # Phase 4: Processing selected video
            st.markdown("### ⚙️ Processing Video...")

            selected_video = st.session_state.selected_video
            st.markdown(f"**Selected:** {selected_video.get('title', 'Unknown')}")

            progress_bar = st.progress(0)
            status_text = st.empty()

            with st.expander("📋 Detailed Progress", expanded=True):
                log_container = st.empty()

                try:
                    import io
                    import contextlib

                    log_stream = io.StringIO()

                    status_text.text("Extracting transcript...")
                    progress_bar.progress(20)

                    with contextlib.redirect_stdout(log_stream):
                        result = st.session_state.workflow.process_selected_video(
                            learning_record_id=st.session_state.learning_record_id,
                            video_id=selected_video['video_id'],
                            video_title=selected_video['title'],
                            language=st.session_state.current_language
                        )

                    # Show logs
                    log_container.code(log_stream.getvalue())

                    progress_bar.progress(100)
                    status_text.text("Processing completed!")

                    st.session_state.processing_result = result
                    st.session_state.search_phase = "completed"
                    st.rerun()

                except Exception as e:
                    progress_bar.progress(100)
                    st.error(f"❌ Error during processing: {str(e)}")

                    if st.button("🔄 Try Again"):
                        st.session_state.search_phase = "video_selection"
                        st.rerun()

        elif st.session_state.search_phase == "completed":
            # Phase 5: Show results
            result = st.session_state.processing_result

            if result.get('status') == 'success':
                st.success("✅ Learning session completed successfully!")

                st.markdown("### 📊 Session Summary")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Topic", st.session_state.current_topic)
                with col2:
                    st.metric("Difficulty", st.session_state.current_difficulty)
                with col3:
                    st.metric("Steps Completed", len(result['steps_completed']))

                # Show steps
                st.markdown("#### ✨ Steps Completed:")
                for step in result['steps_completed']:
                    st.markdown(f"- ✓ {step.replace('_', ' ').title()}")

                # Show Notion link if available
                if 'notion_page_url' in result:
                    st.markdown("#### 📝 Learning Note:")
                    st.markdown(f"[Open in Notion]({result['notion_page_url']})")

                # Show summary preview
                if 'summary' in result:
                    with st.expander("📄 Summary Preview"):
                        st.markdown(result['summary'][:500] + "...")

                # Show transcript info
                if 'transcript_length' in result:
                    st.markdown(f"**Transcript:** {result['transcript_length']:,} characters extracted")

                # Review schedule
                db_manager = st.session_state.db_manager
                schedules = db_manager.get_review_schedules_by_learning_record(st.session_state.learning_record_id)

                if schedules:
                    st.markdown("#### 📅 Review Schedule:")
                    for schedule in schedules:
                        date_str = schedule.review_date.strftime('%Y-%m-%d %H:%M')
                        st.markdown(f"- Review #{schedule.review_number}: {date_str}")

            else:
                st.error("❌ Learning session failed")
                st.markdown(f"**Error:** {result.get('error', 'Unknown error')}")

            # Start new session button
            if st.button("🆕 Start New Session"):
                # Reset state
                st.session_state.search_phase = "input"
                st.session_state.video_results = []
                st.session_state.selected_video = None
                st.session_state.processing_result = None
                st.rerun()

    with tab2:
        st.markdown("### Recent Learning Sessions")

        # Get recent learning records
        db_manager = st.session_state.db_manager
        recent_records = db_manager.get_all_learning_records(limit=10)

        if not recent_records:
            st.info("No learning sessions yet. Start your first session above!")
        else:
            for record in recent_records:
                with st.expander(f"📖 {record.topic} ({record.difficulty})"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Created:** {record.created_at.strftime('%Y-%m-%d %H:%M')}")
                        if record.notion_page_url:
                            st.markdown(f"**Notion:** [View Page]({record.notion_page_url})")
                    with col2:
                        st.markdown(f"**Difficulty:** {record.difficulty}")
                        st.markdown(f"**Record ID:** {record.id}")

                    # Get associated videos
                    videos = db_manager.get_videos_by_learning_record(record.id)
                    if videos:
                        st.markdown("**Videos:**")
                        for video in videos:
                            st.markdown(f"- [{video.title}]({video.url})")

                    # Review button
                    if st.button(f"📝 Review this topic", key=f"review_{record.id}"):
                        st.info(f"Starting review session for: {record.topic}")


if __name__ == "__main__":
    main()
