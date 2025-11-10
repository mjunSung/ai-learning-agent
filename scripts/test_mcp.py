#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MCP Client Test Script

Tests YouTube and Notion MCP clients
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.mcp.manager import MCPManager


def test_youtube_client():
    """Test YouTube MCP Client"""
    print("\n" + "="*60)
    print("YouTube MCP Client Test")
    print("="*60)

    from src.mcp.youtube_client import YouTubeMCPClient

    with YouTubeMCPClient() as client:
        # 1. List available tools
        print("\n1. Available tools:")
        tools = client.list_available_tools()
        for tool in tools:
            print(f"  - {tool.get('name')}: {tool.get('description', 'N/A')}")

        # 2. Get transcript test
        print("\n2. Get transcript test:")
        test_video_id = "kqtD5dpn9C8"  # Python for Beginners
        transcript = client.get_transcript(test_video_id, language="en")

        if transcript:
            print(f"SUCCESS: Transcript retrieved!")
            print(f"   Length: {len(transcript)} characters")
            print(f"   Preview: {transcript[:200]}...")
        else:
            print("FAILED: Could not get transcript")

    print("\nYouTube client test completed!\n")


def test_notion_client():
    """Test Notion MCP Client"""
    print("\n" + "="*60)
    print("Notion MCP Client Test")
    print("="*60)

    from src.mcp.notion_client import NotionMCPClient

    with NotionMCPClient() as client:
        # 1. List available tools
        print("\n1. Available tools:")
        tools = client.list_available_tools()
        for tool in tools:
            print(f"  - {tool.get('name')}: {tool.get('description', 'N/A')}")

        # 2. Search pages test
        print("\n2. Search pages test:")
        results = client.search_pages("Learning", limit=3)
        if results:
            print(f"SUCCESS: Found {len(results)} results")
            for page in results:
                print(f"  - {page.get('title', 'N/A')}")
        else:
            print("No search results (this is OK if no pages exist)")

    print("\nNotion client test completed!\n")


def test_mcp_manager():
    """Test MCP Manager"""
    print("\n" + "="*60)
    print("MCP Manager Test")
    print("="*60)

    with MCPManager() as manager:
        # 1. List available tools
        print("\n1. AI Agent tool list:")
        tools = manager.get_available_tools()
        for tool in tools:
            func = tool["function"]
            print(f"  - {func['name']}: {func['description'][:50]}...")

        # 2. YouTube transcript test
        print("\n2. YouTube transcript test:")
        video_id = "kqtD5dpn9C8"
        result = manager.execute_tool(
            tool_name="get_video_transcript",
            arguments={"video_id": video_id, "language": "en"}
        )
        if result:
            print(f"SUCCESS: Transcript retrieved ({len(result)} chars)")
            print(f"   Preview: {result[:150]}...")
        else:
            print("FAILED: Could not get transcript")

        # 3. Notion search test
        print("\n3. Notion search test:")
        search_results = manager.execute_tool(
            tool_name="search_learning_notes",
            arguments={"keyword": "Learning", "limit": 3}
        )
        if search_results:
            print(f"SUCCESS: Found {len(search_results)} results")
            for page in search_results:
                print(f"  - {page.get('title', 'N/A')}")
        else:
            print("No search results (this is OK if no pages exist)")

    print("\nMCP Manager test completed!\n")


def main():
    """Main test function"""
    print("\n" + "="*60)
    print("MCP Integration Test Suite")
    print("="*60 + "\n")

    try:
        # Test 1: YouTube Client
        test_youtube_client()

        # Test 2: Notion Client
        test_notion_client()

        # Test 3: MCP Manager (Unified Interface)
        test_mcp_manager()

        print("="*60)
        print("All MCP tests completed successfully!")
        print("="*60 + "\n")

        print("Next steps:")
        print("  - Phase 3: AI Agent Core Implementation")
        print("  - docs/DEVELOPMENT.md for details\n")

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
