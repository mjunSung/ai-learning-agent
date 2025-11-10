# -*- coding: utf-8 -*-
"""
Statistics Page

Visualize learning progress and statistics.
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.storage.database import get_db_manager

st.set_page_config(
    page_title="Statistics - AI Learning Agent",
    page_icon="=Ê",
    layout="wide"
)

# Initialize
if 'db_manager' not in st.session_state:
    st.session_state.db_manager = get_db_manager()


def main():
    st.title("=Ê Learning Statistics")
    st.markdown("Track your learning journey with detailed analytics!")

    db_manager = st.session_state.db_manager

    # Time period selector
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        time_period = st.selectbox(
            "Time Period",
            [7, 14, 30, 90, 365],
            index=2,
            format_func=lambda x: f"Last {x} days"
        )

    # Get statistics
    stats = db_manager.get_learning_stats(days=time_period)

    # Key metrics
    st.markdown("### =È Key Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Learning Records",
            stats['total_learning_records'],
            help="Total number of topics learned"
        )

    with col2:
        st.metric(
            "Videos Watched",
            stats['total_videos_watched'],
            help="Total educational videos watched"
        )

    with col3:
        st.metric(
            "Reviews Completed",
            stats['completed_reviews'],
            help="Number of review sessions completed"
        )

    with col4:
        completion_rate = 0
        total_reviews = stats['completed_reviews'] + stats['pending_reviews']
        if total_reviews > 0:
            completion_rate = int((stats['completed_reviews'] / total_reviews) * 100)

        st.metric(
            "Completion Rate",
            f"{completion_rate}%",
            help="Percentage of scheduled reviews completed"
        )

    st.markdown("---")

    # Charts
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### =Ú Learning Records by Difficulty")

        # Get all records
        all_records = db_manager.get_all_learning_records(limit=100)

        if all_records:
            # Count by difficulty
            difficulty_counts = {}
            for record in all_records:
                diff = record.difficulty or "Unknown"
                difficulty_counts[diff] = difficulty_counts.get(diff, 0) + 1

            # Create pie chart
            fig = go.Figure(data=[go.Pie(
                labels=list(difficulty_counts.keys()),
                values=list(difficulty_counts.values()),
                hole=.3
            )])

            fig.update_layout(
                title="Distribution by Difficulty Level",
                height=400
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No learning records yet. Start learning to see statistics!")

    with col2:
        st.markdown("### =Ý Review Status")

        # Review status
        review_data = {
            'Status': ['Completed', 'Pending'],
            'Count': [stats['completed_reviews'], stats['pending_reviews']]
        }

        fig = go.Figure(data=[go.Bar(
            x=review_data['Status'],
            y=review_data['Count'],
            marker_color=['#4CAF50', '#FF9800']
        )])

        fig.update_layout(
            title="Review Completion Status",
            xaxis_title="Status",
            yaxis_title="Count",
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

    # Timeline
    st.markdown("### =Å Learning Timeline")

    all_records = db_manager.get_all_learning_records(limit=50)

    if all_records:
        # Create timeline data
        timeline_data = []
        for record in all_records:
            timeline_data.append({
                'Date': record.created_at.date(),
                'Topic': record.topic,
                'Difficulty': record.difficulty or 'Unknown'
            })

        df = pd.DataFrame(timeline_data)

        # Group by date and count
        daily_counts = df.groupby('Date').size().reset_index(name='Count')

        fig = px.line(
            daily_counts,
            x='Date',
            y='Count',
            title='Learning Activity Over Time',
            markers=True
        )

        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Topics Learned",
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

        # Recent topics table
        st.markdown("### =Ö Recent Topics")

        recent_df = df.head(10)
        st.dataframe(
            recent_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No learning records yet. Start your first learning session!")

    st.markdown("---")

    # Detailed breakdown
    with st.expander("=Ë Detailed Breakdown"):
        st.markdown("#### All Learning Records")

        if all_records:
            records_data = []
            for record in all_records:
                videos = db_manager.get_videos_by_learning_record(record.id)

                records_data.append({
                    'ID': record.id,
                    'Topic': record.topic,
                    'Difficulty': record.difficulty or 'Unknown',
                    'Created': record.created_at.strftime('%Y-%m-%d'),
                    'Videos': len(videos)
                })

            records_df = pd.DataFrame(records_data)
            st.dataframe(
                records_df,
                use_container_width=True,
                hide_index=True
            )

            # Export option
            csv = records_df.to_csv(index=False)
            st.download_button(
                label="=å Download as CSV",
                data=csv,
                file_name=f"learning_records_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No records to display")

    # Insights
    st.markdown("---")
    st.markdown("### =¡ Insights")

    if stats['total_learning_records'] > 0:
        avg_reviews = stats['completed_reviews'] / stats['total_learning_records']

        col1, col2 = st.columns(2)

        with col1:
            st.info(f"""
            **Learning Pace**

            You've learned {stats['total_learning_records']} topics in the last {time_period} days.
            That's an average of {stats['total_learning_records'] / time_period:.1f} topics per day!
            """)

        with col2:
            st.success(f"""
            **Review Consistency**

            You've completed {stats['completed_reviews']} reviews.
            Average of {avg_reviews:.1f} reviews per topic learned.
            Keep up the great work! <‰
            """)
    else:
        st.info("Start learning to see personalized insights!")


if __name__ == "__main__":
    main()
