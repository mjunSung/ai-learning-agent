# -*- coding: utf-8 -*-
"""
Notion MCP Client

MCP protocol client for Notion API server.
Communicates via JSON-RPC over stdio using subprocess.
"""

import json
import subprocess
import os
from typing import Optional, Dict, Any, List
from config.settings import settings


class NotionMCPClient:
    """Notion MCP server client"""

    def __init__(
        self,
        server_path: str = "/opt/homebrew/bin/notion-mcp-server",
        api_key: Optional[str] = None
    ):
        """
        Initialize NotionMCPClient

        Args:
            server_path: MCP server executable path
            api_key: Notion API Key (falls back to environment variable)
        """
        self.server_path = server_path
        self.api_key = api_key or settings.NOTION_API_KEY
        self.process: Optional[subprocess.Popen] = None
        self.request_id = 0

    def start(self) -> None:
        """Start MCP server process"""
        if self.process is None:
            # Pass Notion API Key as environment variable
            env = os.environ.copy()
            env["NOTION_API_KEY"] = self.api_key

            self.process = subprocess.Popen(
                [self.server_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                env=env
            )
            print(f"Notion MCP server started: {self.server_path}")

    def stop(self) -> None:
        """Stop MCP server process"""
        if self.process:
            self.process.terminate()
            self.process.wait()
            self.process = None
            print("Notion MCP server stopped")

    def _send_request(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Send JSON-RPC request

        Args:
            method: RPC method name
            params: Method parameters

        Returns:
            Response dictionary

        Raises:
            RuntimeError: If server not started or response error
        """
        if self.process is None:
            raise RuntimeError("MCP server not started. Call start() first.")

        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params or {}
        }

        # Send request
        request_json = json.dumps(request) + "\n"
        self.process.stdin.write(request_json)
        self.process.stdin.flush()

        # Receive response
        response_line = self.process.stdout.readline()
        if not response_line:
            raise RuntimeError("No response from MCP server")

        response = json.loads(response_line)

        # Check error
        if "error" in response:
            error = response["error"]
            raise RuntimeError(f"MCP error: {error.get('message', 'Unknown error')}")

        return response.get("result", {})

    def create_page(
        self,
        parent_id: str,
        title: str,
        content: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Create Notion page using direct API

        Args:
            parent_id: Parent page or database ID
            title: Page title
            content: Page content (Markdown)
            properties: Additional properties (database properties)

        Returns:
            Created page ID or None
        """
        try:
            # Use Notion SDK directly instead of MCP server
            from notion_client import Client

            notion = Client(auth=self.api_key)

            # Convert content from Markdown to Notion blocks
            children = []
            if content:
                # Split content by lines and create blocks
                lines = content.split('\n')
                for line in lines:
                    if line.strip():
                        # Simple conversion: treat as paragraph
                        if line.startswith('# '):
                            children.append({
                                "object": "block",
                                "type": "heading_1",
                                "heading_1": {
                                    "rich_text": [{"type": "text", "text": {"content": line[2:]}}]
                                }
                            })
                        elif line.startswith('## '):
                            children.append({
                                "object": "block",
                                "type": "heading_2",
                                "heading_2": {
                                    "rich_text": [{"type": "text", "text": {"content": line[3:]}}]
                                }
                            })
                        elif line.startswith('### '):
                            children.append({
                                "object": "block",
                                "type": "heading_3",
                                "heading_3": {
                                    "rich_text": [{"type": "text", "text": {"content": line[4:]}}]
                                }
                            })
                        else:
                            children.append({
                                "object": "block",
                                "type": "paragraph",
                                "paragraph": {
                                    "rich_text": [{"type": "text", "text": {"content": line}}]
                                }
                            })

            # Create page
            new_page = notion.pages.create(
                parent={"page_id": parent_id},
                properties={
                    "title": {
                        "title": [
                            {
                                "type": "text",
                                "text": {"content": title}
                            }
                        ]
                    }
                },
                children=children[:100] if children else []  # Notion API limit: 100 blocks
            )

            return new_page["id"]

        except Exception as e:
            print(f"Failed to create page: {e}")
            return None

    def append_to_page(
        self,
        page_id: str,
        content: str
    ) -> bool:
        """
        Append content to page

        Args:
            page_id: Page ID
            content: Content to append (Markdown)

        Returns:
            Success status
        """
        try:
            self._send_request(
                method="tools/call",
                params={
                    "name": "append_to_page",
                    "arguments": {
                        "page_id": page_id,
                        "content": content
                    }
                }
            )
            return True

        except Exception as e:
            print(f"Failed to append content: {e}")
            return False

    def search_pages(
        self,
        query: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search pages

        Args:
            query: Search query
            limit: Maximum number of results

        Returns:
            Page list [{"id": "...", "title": "...", "url": "..."}, ...]
        """
        try:
            # Use official Notion API method name
            result = self._send_request(
                method="tools/call",
                params={
                    "name": "API-post-search",
                    "arguments": {
                        "query": query,
                        "page_size": limit
                    }
                }
            )

            # Extract search results
            if "content" in result:
                content_data = result["content"]
                # Parse the response - it should contain results array
                if isinstance(content_data, list):
                    results = content_data[0].get("text", "")
                    # Try to parse JSON if it's a string
                    if isinstance(results, str):
                        import json
                        try:
                            data = json.loads(results)
                            return data.get("results", [])
                        except:
                            pass
                return content_data if isinstance(content_data, list) else []

            return []

        except Exception as e:
            print(f"Failed to search: {e}")
            return []

    def get_page_content(self, page_id: str) -> Optional[str]:
        """
        Get page content

        Args:
            page_id: Page ID

        Returns:
            Page content (Markdown) or None
        """
        try:
            result = self._send_request(
                method="tools/call",
                params={
                    "name": "get_page",
                    "arguments": {
                        "page_id": page_id
                    }
                }
            )

            # Extract page content
            if "content" in result:
                content_data = result["content"]
                if isinstance(content_data, str):
                    return content_data
                elif isinstance(content_data, dict):
                    return content_data.get("markdown", "")

            return None

        except Exception as e:
            print(f"Failed to get page: {e}")
            return None

    def list_available_tools(self) -> List[Dict[str, Any]]:
        """
        List available MCP tools

        Returns:
            Tool list [{"name": "...", "description": "...", "inputSchema": {...}}, ...]
        """
        try:
            result = self._send_request(method="tools/list")
            return result.get("tools", [])
        except Exception as e:
            print(f"Failed to list tools: {e}")
            return []

    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()


# Singleton instance
_notion_client_instance = None


def get_notion_client() -> NotionMCPClient:
    """
    Get NotionMCPClient singleton instance

    Returns:
        NotionMCPClient instance
    """
    global _notion_client_instance
    if _notion_client_instance is None:
        _notion_client_instance = NotionMCPClient()
    return _notion_client_instance


if __name__ == "__main__":
    """Test code"""
    print("\n" + "="*60)
    print("Notion MCP Client Test")
    print("="*60 + "\n")

    with NotionMCPClient() as client:
        # 1. List available tools
        print("1. Available tools:")
        tools = client.list_available_tools()
        for tool in tools:
            print(f"  - {tool.get('name')}: {tool.get('description', 'N/A')}")

        # 2. Search pages test
        print("\n2. Search pages test:")
        results = client.search_pages("Learning", limit=3)
        if results:
            print(f"Search results: {len(results)}")
            for page in results:
                print(f"  - {page.get('title', 'N/A')}")
        else:
            print("No search results")

    print("\nTest completed!")
