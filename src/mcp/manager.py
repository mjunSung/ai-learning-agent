# -*- coding: utf-8 -*-
"""
MCP Manager

Manages multiple MCP clients and provides unified tools for AI Agent.
"""

from typing import Dict, Any, List, Optional, Callable
from src.mcp.youtube_client import YouTubeMCPClient
from src.mcp.notion_client import NotionMCPClient
from config.settings import settings


class MCPManager:
    """
    MCP Client Manager

    Manages multiple MCP servers (YouTube, Notion) and provides
    unified interface for AI Agent to call.
    """

    def __init__(self):
        """Initialize MCPManager"""
        self.youtube_client = YouTubeMCPClient()
        self.notion_client = NotionMCPClient()
        self._started = False

    def start_all(self) -> None:
        """Start all MCP servers"""
        if not self._started:
            self.youtube_client.start()
            self.notion_client.start()
            self._started = True
            print("All MCP servers started")

    def stop_all(self) -> None:
        """Stop all MCP servers"""
        if self._started:
            self.youtube_client.stop()
            self.notion_client.stop()
            self._started = False
            print("All MCP servers stopped")

    # =====================================================
    # YouTube Methods
    # =====================================================

    def get_video_transcript(
        self,
        video_id: str,
        language: str = "ko"
    ) -> Optional[str]:
        """
        Get YouTube video transcript

        Args:
            video_id: YouTube video ID
            language: Transcript language (default: "ko", English: "en")

        Returns:
            Full transcript text or None
        """
        return self.youtube_client.get_transcript(video_id, language)

    # =====================================================
    # Notion Methods
    # =====================================================

    def create_learning_note(
        self,
        title: str,
        content: str,
        parent_id: Optional[str] = None
    ) -> Optional[str]:
        """
        Create learning note in Notion

        Args:
            title: Note title
            content: Note content (Markdown)
            parent_id: Parent page ID (default: settings.NOTION_PARENT_PAGE_ID)

        Returns:
            Created page ID or None
        """
        parent = parent_id or settings.NOTION_PARENT_PAGE_ID
        if not parent:
            print("NOTION_PARENT_PAGE_ID not configured")
            return None

        return self.notion_client.create_page(
            parent_id=parent,
            title=title,
            content=content
        )

    def append_to_learning_note(
        self,
        page_id: str,
        content: str
    ) -> bool:
        """
        Append content to learning note

        Args:
            page_id: Page ID
            content: Content to append

        Returns:
            Success status
        """
        return self.notion_client.append_to_page(page_id, content)

    def search_learning_notes(
        self,
        keyword: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search learning notes

        Args:
            keyword: Search keyword
            limit: Maximum number of results

        Returns:
            Search result list
        """
        return self.notion_client.search_pages(keyword, limit)

    def get_learning_note_content(self, page_id: str) -> Optional[str]:
        """
        Get learning note content

        Args:
            page_id: Page ID

        Returns:
            Page content (Markdown)
        """
        return self.notion_client.get_page_content(page_id)

    # =====================================================
    # Unified Tool Interface for AI Agent
    # =====================================================

    def get_available_tools(self) -> List[Dict[str, Any]]:
        """
        Get all available tools for AI Agent

        Returns tools in OpenAI Function Calling format.

        Returns:
            Tool list (OpenAI Function Schema)
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_video_transcript",
                    "description": "Get YouTube video transcript. Useful for learning from video content.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "video_id": {
                                "type": "string",
                                "description": "YouTube video ID (e.g. dQw4w9WgXcQ)"
                            },
                            "language": {
                                "type": "string",
                                "description": "Transcript language code (default: ko, English: en)",
                                "default": "ko"
                            }
                        },
                        "required": ["video_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_learning_note",
                    "description": "Create new learning note in Notion. Organize learning content systematically.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string",
                                "description": "Note title"
                            },
                            "content": {
                                "type": "string",
                                "description": "Note content (Markdown format)"
                            },
                            "parent_id": {
                                "type": "string",
                                "description": "Parent page ID (optional, uses environment variable default)"
                            }
                        },
                        "required": ["title", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "append_to_learning_note",
                    "description": "Append content to existing learning note.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "page_id": {
                                "type": "string",
                                "description": "Note page ID"
                            },
                            "content": {
                                "type": "string",
                                "description": "Content to append (Markdown format)"
                            }
                        },
                        "required": ["page_id", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_learning_notes",
                    "description": "Search learning notes in Notion.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "keyword": {
                                "type": "string",
                                "description": "Search keyword"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of results (default: 10)",
                                "default": 10
                            }
                        },
                        "required": ["keyword"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_learning_note_content",
                    "description": "Get full content of a learning note.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "page_id": {
                                "type": "string",
                                "description": "Note page ID"
                            }
                        },
                        "required": ["page_id"]
                    }
                }
            }
        ]

    def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Execute tool (for AI Agent)

        Args:
            tool_name: Tool name
            arguments: Tool parameters

        Returns:
            Tool execution result

        Raises:
            ValueError: If tool does not exist
        """
        # Tool mapping
        tool_map: Dict[str, Callable] = {
            "get_video_transcript": self.get_video_transcript,
            "create_learning_note": self.create_learning_note,
            "append_to_learning_note": self.append_to_learning_note,
            "search_learning_notes": self.search_learning_notes,
            "get_learning_note_content": self.get_learning_note_content
        }

        if tool_name not in tool_map:
            raise ValueError(f"Tool not found: {tool_name}")

        # Execute tool
        tool_func = tool_map[tool_name]
        try:
            result = tool_func(**arguments)
            return result
        except Exception as e:
            print(f"Tool execution error ({tool_name}): {e}")
            raise

    def __enter__(self):
        """Context manager entry"""
        self.start_all()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop_all()


# Singleton instance
_mcp_manager_instance = None


def get_mcp_manager() -> MCPManager:
    """
    Get MCPManager singleton instance

    Returns:
        MCPManager instance
    """
    global _mcp_manager_instance
    if _mcp_manager_instance is None:
        _mcp_manager_instance = MCPManager()
    return _mcp_manager_instance


if __name__ == "__main__":
    """Test code"""
    print("\n" + "="*60)
    print("MCP Manager Test")
    print("="*60 + "\n")

    with MCPManager() as manager:
        # 1. List available tools
        print("1. AI Agent tool list:")
        tools = manager.get_available_tools()
        for tool in tools:
            func = tool["function"]
            print(f"  - {func['name']}: {func['description']}")

        # 2. YouTube transcript test
        print("\n2. YouTube transcript test:")
        video_id = "kqtD5dpn9C8"  # Python tutorial
        result = manager.execute_tool(
            tool_name="get_video_transcript",
            arguments={"video_id": video_id, "language": "en"}
        )
        if result:
            print(f"Transcript retrieved ({len(result)} chars)")
            print(f"   Preview: {result[:150]}...")
        else:
            print("Failed to get transcript")

        # 3. Notion search test
        print("\n3. Notion search test:")
        search_results = manager.execute_tool(
            tool_name="search_learning_notes",
            arguments={"keyword": "Learning", "limit": 3}
        )
        if search_results:
            print(f"Search results: {len(search_results)}")
            for page in search_results:
                print(f"  - {page.get('title', 'N/A')}")
        else:
            print("No search results")

    print("\nTest completed!")
