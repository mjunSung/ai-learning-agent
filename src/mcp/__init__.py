# -*- coding: utf-8 -*-
"""
MCP (Model Context Protocol) Client Module

Communicates with external services (YouTube, Notion) via MCP protocol.
"""

from src.mcp.youtube_client import YouTubeMCPClient
from src.mcp.notion_client import NotionMCPClient
from src.mcp.manager import MCPManager

__all__ = [
    "YouTubeMCPClient",
    "NotionMCPClient",
    "MCPManager"
]
