#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Agent Test Script

Tests the LearningAgent and LearningWorkflow functionality.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agent.core import LearningAgent
from src.agent.workflows import LearningWorkflow


def test_basic_agent():
    """Test basic agent conversation"""
    print("\n" + "="*60)
    print("Test 1: Basic Agent Conversation")
    print("="*60 + "\n")

    with LearningAgent() as agent:
        # Simple conversation test
        print("User: What is Python?")
        response = agent.chat("What is Python? Give me a brief explanation.")
        print(f"\nAgent: {response}\n")

        # Clear history for next test
        agent.clear_history()

    print("Basic agent test completed!\n")


def test_youtube_search():
    """Test YouTube search functionality"""
    print("\n" + "="*60)
    print("Test 2: YouTube Search Integration")
    print("="*60 + "\n")

    with LearningAgent() as agent:
        print("User: Search for Python tutorial videos")
        response = agent.chat("Search YouTube for beginner Python tutorial videos and show me the top 3 results with their details.")
        print(f"\nAgent: {response}\n")

    print("YouTube search test completed!\n")


def test_mcp_tools():
    """Test MCP tool calling"""
    print("\n" + "="*60)
    print("Test 3: MCP Tool Integration")
    print("="*60 + "\n")

    with LearningAgent() as agent:
        # Test Notion search
        print("User: Search my Notion for learning notes")
        response = agent.chat("Search my Notion workspace for any pages about 'learning' or 'tutorial'.")
        print(f"\nAgent: {response}\n")

        agent.clear_history()

        # Test transcript extraction (if we have a valid video ID)
        print("\nUser: Get transcript from a video")
        response = agent.chat("Get the transcript from YouTube video ID 'kqtD5dpn9C8'. If it fails, that's okay, just let me know.")
        print(f"\nAgent: {response}\n")

    print("MCP tools test completed!\n")


def test_learning_workflow():
    """Test complete learning workflow"""
    print("\n" + "="*60)
    print("Test 4: Complete Learning Workflow")
    print("="*60 + "\n")

    workflow = LearningWorkflow()

    # Note: This test will make actual API calls and create records
    print("WARNING: This test will:")
    print("  - Search YouTube")
    print("  - Extract transcripts")
    print("  - Create Notion pages")
    print("  - Add database records")
    print("\nSkipping full workflow test in automated testing.")
    print("To test manually, run:")
    print("  workflow.learn_topic('Python functions', difficulty='Beginner')")

    # Test getting today's reviews instead
    print("\nChecking today's review schedule...")
    reviews = workflow.get_today_reviews()
    print(f"Reviews scheduled for today: {len(reviews)}")
    for review in reviews:
        print(f"  - {review['topic']} (Review #{review['review_number']})")

    print("\nLearning workflow test completed!\n")


def test_conversation_flow():
    """Test multi-turn conversation with tool usage"""
    print("\n" + "="*60)
    print("Test 5: Multi-turn Conversation Flow")
    print("="*60 + "\n")

    with LearningAgent() as agent:
        # Multi-turn conversation
        print("Turn 1: Initial request")
        response1 = agent.chat("I want to learn about Python decorators. Can you help?")
        print(f"Agent: {response1}\n")

        print("\nTurn 2: Follow-up")
        response2 = agent.chat("Yes, please search for a good tutorial video.")
        print(f"Agent: {response2}\n")

        print("\nTurn 3: Another follow-up")
        response3 = agent.chat("What are the key concepts I should focus on?")
        print(f"Agent: {response3}\n")

    print("Conversation flow test completed!\n")


def main():
    """Main test function"""
    print("\n" + "="*60)
    print("AI Learning Agent - Test Suite")
    print("="*60 + "\n")

    try:
        # Test 1: Basic agent
        test_basic_agent()

        # Test 2: YouTube search (requires API key)
        if True:  # Set to False to skip YouTube tests
            test_youtube_search()

        # Test 3: MCP tools
        test_mcp_tools()

        # Test 4: Learning workflow
        test_learning_workflow()

        # Test 5: Conversation flow
        test_conversation_flow()

        print("="*60)
        print("All tests completed!")
        print("="*60 + "\n")

        print("Next steps:")
        print("  - Run manual workflow test:")
        print("    python -c \"from src.agent.workflows import LearningWorkflow; w=LearningWorkflow(); w.learn_topic('Python basics')\"")
        print("  - Start Streamlit UI:")
        print("    streamlit run src/ui/app.py\n")

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
