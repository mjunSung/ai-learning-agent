# -*- coding: utf-8 -*-
"""
AI Learning Agent - Main Application

Streamlit-based web interface for learning management.
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agent.workflows import LearningWorkflow
from src.storage.database import get_db_manager
from src.mcp.manager import MCPManager

st.set_page_config(
    page_title="AI Learning Agent",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_session_state():
    """Initialize session state variables"""
    if 'mcp_manager' not in st.session_state:
        st.session_state.mcp_manager = MCPManager()

    if 'db_manager' not in st.session_state:
        st.session_state.db_manager = get_db_manager()

    if 'workflow' not in st.session_state:
        # Share MCP manager with workflow's agent
        st.session_state.workflow = LearningWorkflow()
        st.session_state.workflow.agent.mcp_manager = st.session_state.mcp_manager

    if 'mcp_started' not in st.session_state:
        st.session_state.mcp_started = False

    if 'messages' not in st.session_state:
        st.session_state.messages = []


def start_mcp_servers():
    """Start MCP servers if not already started"""
    if not st.session_state.mcp_started:
        try:
            st.session_state.mcp_manager.start_all()
            st.session_state.mcp_started = True
            st.success("MCP 서버가 시작되었습니다!")
        except Exception as e:
            st.error(f"MCP 서버 시작 실패: {str(e)}")


def stop_mcp_servers():
    """Stop MCP servers"""
    if st.session_state.mcp_started:
        try:
            st.session_state.mcp_manager.stop_all()
            st.session_state.mcp_started = False
            st.info("MCP 서버가 중지되었습니다.")
        except Exception as e:
            st.error(f"MCP 서버 중지 실패: {str(e)}")


def main():
    initialize_session_state()
    
    # Sidebar
    with st.sidebar:
        st.title("🎓 AI Learning Agent")
        st.markdown("---")
        
        # MCP Server Status
        st.markdown("### 🔌 MCP Server")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("▶️ 시작", disabled=st.session_state.mcp_started):
                start_mcp_servers()
        
        with col2:
            if st.button("⏹️ 중지", disabled=not st.session_state.mcp_started):
                stop_mcp_servers()
        
        status_text = "🟢 실행 중" if st.session_state.mcp_started else "🔴 중지됨"
        st.markdown(f"**상태:** {status_text}")
        
        st.markdown("---")
        
        # Quick Stats
        st.markdown("### 📊 빠른 통계")
        
        db_manager = st.session_state.db_manager
        stats = db_manager.get_learning_stats(days=30)
        
        st.metric("학습 기록", stats['total_learning_records'])
        st.metric("영상 시청", stats['total_videos_watched'])
        st.metric("완료된 복습", stats['completed_reviews'])
        st.metric("대기 중 복습", stats['pending_reviews'])
        
        st.markdown("---")
        
        # Navigation
        st.markdown("### 📍 메뉴")
        st.markdown("""
        - 🏠 **홈**: 대시보드 및 AI 채팅
        - 📚 **학습 세션**: 새로운 주제 학습
        - 📝 **복습 대시보드**: 복습 관리
        - 📈 **통계**: 학습 분석
        """)
    
    # Main content
    st.title("🏠 AI Learning Agent 대시보드")
    st.markdown("MCP 기반 AI 학습 에이전트에 오신 것을 환영합니다!")
    
    # Tabs
    tab1, tab2 = st.tabs(["💬 AI 채팅", "📊 대시보드"])
    
    with tab1:
        st.markdown("### 💬 AI Learning Assistant")
        st.markdown("학습과 관련된 모든 질문을 해보세요!")
        
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("무엇을 도와드릴까요?"):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Generate response
            with st.chat_message("assistant"):
                with st.spinner("생각 중..."):
                    try:
                        workflow = st.session_state.workflow
                        response = workflow.agent.chat(prompt)
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        error_msg = f"오류가 발생했습니다: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})
    
    with tab2:
        st.markdown("### 📊 학습 현황")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "이번 달 학습",
                stats['total_learning_records'],
                help="지난 30일간 학습한 주제 수"
            )
        
        with col2:
            st.metric(
                "시청한 영상",
                stats['total_videos_watched'],
                help="학습에 사용한 YouTube 영상 수"
            )
        
        with col3:
            completion_rate = 0
            total_reviews = stats['completed_reviews'] + stats['pending_reviews']
            if total_reviews > 0:
                completion_rate = int((stats['completed_reviews'] / total_reviews) * 100)
            
            st.metric(
                "복습 완료율",
                f"{completion_rate}%",
                help="스케줄된 복습 중 완료된 비율"
            )
        
        with col4:
            today_reviews = db_manager.get_today_reviews()
            st.metric(
                "오늘의 복습",
                len(today_reviews),
                help="오늘 예정된 복습 세션"
            )
        
        st.markdown("---")
        
        # Recent learning records
        st.markdown("### 📚 최근 학습 기록")
        
        recent_records = db_manager.get_all_learning_records(limit=5)
        
        if recent_records:
            for record in recent_records:
                with st.expander(f"📖 {record.topic} - {record.created_at.strftime('%Y-%m-%d')}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown(f"**난이도:** {record.difficulty or 'Unknown'}")
                        st.markdown(f"**생성일:** {record.created_at.strftime('%Y-%m-%d %H:%M')}")
                    
                    with col2:
                        videos = db_manager.get_videos_by_learning_record(record.id)
                        st.markdown(f"**영상 수:** {len(videos)}")
                        
                        reviews = db_manager.get_review_schedules_by_learning_record(record.id)
                        completed = sum(1 for r in reviews if r.completed)
                        st.markdown(f"**복습 진행:** {completed}/{len(reviews)}")
                    
                    if record.notion_page_id:
                        st.markdown(f"**Notion 페이지 ID:** `{record.notion_page_id}`")
        else:
            st.info("아직 학습 기록이 없습니다. 학습 세션을 시작해보세요!")
        
        st.markdown("---")
        
        # Today's reviews
        st.markdown("### 📝 오늘의 복습")
        
        today_reviews = db_manager.get_today_reviews()
        
        if today_reviews:
            for schedule in today_reviews:
                learning_record = schedule.learning_record
                
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**{learning_record.topic}**")
                
                with col2:
                    st.markdown(f"복습 #{schedule.review_number}")
                
                with col3:
                    if st.button("시작", key=f"review_{schedule.id}"):
                        st.switch_page("pages/2_review_dashboard.py")
        else:
            st.success("오늘은 예정된 복습이 없습니다! 🎉")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center'>
        <p>Made with ❤️ using OpenAI, MCP, and Streamlit</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
