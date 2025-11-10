# -*- coding: utf-8 -*-
"""
Review Dashboard Page

Track and manage review sessions based on spaced repetition.
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agent.workflows import LearningWorkflow
from src.storage.database import get_db_manager

st.set_page_config(
    page_title="Review Dashboard - AI Learning Agent",
    page_icon="=Ý",
    layout="wide"
)

# Initialize
if 'workflow' not in st.session_state:
    st.session_state.workflow = LearningWorkflow()
if 'db_manager' not in st.session_state:
    st.session_state.db_manager = get_db_manager()


def main():
    st.title("=Ý Review Dashboard")
    st.markdown("Stay on top of your learning with spaced repetition reviews!")

    db_manager = st.session_state.db_manager

    # Summary metrics
    st.markdown("### =Ê Review Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        today_reviews = db_manager.get_today_reviews()
        st.metric("Today's Reviews", len(today_reviews))

    with col2:
        upcoming_reviews = db_manager.get_upcoming_reviews(days_ahead=7)
        st.metric("This Week", len(upcoming_reviews))

    with col3:
        stats = db_manager.get_learning_stats(days=30)
        st.metric("Completed (30d)", stats['completed_reviews'])

    with col4:
        st.metric("Pending", stats['pending_reviews'])

    st.markdown("---")

    # Tabs
    tab1, tab2, tab3 = st.tabs(["=Å Today's Reviews", "= Upcoming Reviews", " Completed Reviews"])

    with tab1:
        st.markdown("### Today's Reviews")

        today_reviews = db_manager.get_today_reviews()

        if not today_reviews:
            st.success("<‰ No reviews scheduled for today! Take a break or learn something new.")
        else:
            st.info(f"You have {len(today_reviews)} review(s) scheduled for today.")

            for schedule in today_reviews:
                learning_record = schedule.learning_record

                with st.expander(f"=Ö {learning_record.topic} - Review #{schedule.review_number}"):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown(f"**Topic:** {learning_record.topic}")
                        st.markdown(f"**Difficulty:** {learning_record.difficulty}")
                        st.markdown(f"**Originally Learned:** {learning_record.created_at.strftime('%Y-%m-%d')}")

                    with col2:
                        st.markdown(f"**Review Number:** {schedule.review_number}")
                        st.markdown(f"**Scheduled For:** {schedule.review_date.strftime('%Y-%m-%d %H:%M')}")

                    # Review actions
                    st.markdown("---")

                    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])

                    with col_btn1:
                        if st.button("<¯ Start Review", key=f"start_{schedule.id}"):
                            st.session_state[f"reviewing_{schedule.id}"] = True
                            st.rerun()

                    with col_btn2:
                        if st.button(" Mark Complete", key=f"complete_{schedule.id}"):
                            db_manager.mark_review_completed(schedule.id)
                            st.success("Review marked as completed!")
                            st.rerun()

                    # Review session
                    if st.session_state.get(f"reviewing_{schedule.id}", False):
                        st.markdown("---")
                        st.markdown("#### <¯ Review Session")

                        with st.spinner("Generating review questions..."):
                            workflow = st.session_state.workflow
                            review_content = workflow.review_topic(learning_record.id)

                        st.markdown(review_content)

                        # Notes
                        notes = st.text_area(
                            "Review Notes",
                            key=f"notes_{schedule.id}",
                            placeholder="How did the review go? Any insights?"
                        )

                        if st.button("=¾ Save & Complete", key=f"save_{schedule.id}"):
                            db_manager.mark_review_completed(schedule.id, notes=notes)
                            st.session_state[f"reviewing_{schedule.id}"] = False
                            st.success("Review completed and saved!")
                            st.rerun()

    with tab2:
        st.markdown("### Upcoming Reviews (Next 7 Days)")

        upcoming_reviews = db_manager.get_upcoming_reviews(days_ahead=7)

        if not upcoming_reviews:
            st.info("No reviews scheduled for the next 7 days.")
        else:
            # Group by date
            reviews_by_date = {}
            for schedule in upcoming_reviews:
                date_key = schedule.review_date.date()
                if date_key not in reviews_by_date:
                    reviews_by_date[date_key] = []
                reviews_by_date[date_key].append(schedule)

            # Display by date
            for date_key in sorted(reviews_by_date.keys()):
                schedules = reviews_by_date[date_key]
                date_str = date_key.strftime('%Y-%m-%d (%A)')

                with st.expander(f"=Å {date_str} - {len(schedules)} review(s)"):
                    for schedule in schedules:
                        learning_record = schedule.learning_record

                        col1, col2, col3 = st.columns([2, 1, 1])
                        with col1:
                            st.markdown(f"**{learning_record.topic}**")
                        with col2:
                            st.markdown(f"Review #{schedule.review_number}")
                        with col3:
                            st.markdown(f"{learning_record.difficulty}")

    with tab3:
        st.markdown("### Completed Reviews (Last 30 Days)")

        # Get all review schedules and filter completed ones
        all_schedules = db_manager.get_upcoming_reviews(days_ahead=30)

        # For this demo, we'll show placeholder
        # In real implementation, add a method to get completed reviews
        st.info("Showing recently completed reviews...")

        # Placeholder - would need to implement get_completed_reviews() method
        st.markdown("""
        **Example completed reviews would appear here:**
        - Python Decorators - Review #1 
        - React Hooks - Review #2 
        - Machine Learning Basics - Review #1 
        """)

    st.markdown("---")

    # Spaced Repetition Info
    with st.expander("9 About Spaced Repetition"):
        st.markdown("""
        ### Ebbinghaus Forgetting Curve

        This system uses scientifically-proven spaced repetition intervals:

        - **Review #1:** 1 day after learning
        - **Review #2:** 3 days after learning
        - **Review #3:** 7 days after learning
        - **Review #4:** 14 days after learning
        - **Review #5:** 30 days after learning

        Regular reviews at these intervals help move information from short-term to long-term memory!
        """)


if __name__ == "__main__":
    main()
