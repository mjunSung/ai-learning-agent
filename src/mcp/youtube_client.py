# -*- coding: utf-8 -*-
"""
YouTube MCP Client

MCP protocol client for YouTube transcript server.
Communicates via JSON-RPC over stdio using subprocess.
"""

import json
import subprocess
from typing import Optional, Dict, Any, List
from config.settings import settings


class YouTubeMCPClient:
    """YouTube MCP server client"""

    def __init__(self, server_path: str = "/opt/homebrew/bin/mcp-server-youtube-transcript"):
        """
        Initialize YouTubeMCPClient

        Args:
            server_path: MCP server executable path
        """
        self.server_path = server_path
        self.process: Optional[subprocess.Popen] = None
        self.request_id = 0

    def start(self) -> None:
        """Start MCP server process"""
        if self.process is None:
            self.process = subprocess.Popen(
                [self.server_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            print(f"YouTube MCP server started: {self.server_path}")

    def stop(self) -> None:
        """Stop MCP server process"""
        if self.process:
            self.process.terminate()
            self.process.wait()
            self.process = None
            print("YouTube MCP server stopped")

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

    def get_transcript(
        self,
        video_id: str,
        language: str = "ko"
    ) -> Optional[str]:
        """
        Get YouTube video transcript

        Args:
            video_id: YouTube video ID (e.g. "dQw4w9WgXcQ")
            language: Transcript language code (default: "ko")

        Returns:
            Full transcript text or None
        """
        try:
            # Use youtube-transcript-api directly instead of MCP server
            # MCP server has a bug where it ignores language parameter
            from youtube_transcript_api import YouTubeTranscriptApi

            # Get list of available transcripts
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)

            # Find transcript in requested language
            transcript_obj = None
            for t in transcript_list:
                if t.language_code == language:
                    transcript_obj = t
                    break

            # If not found, try English
            if not transcript_obj:
                for t in transcript_list:
                    if t.language_code == 'en':
                        transcript_obj = t
                        break

            # If still not found, use first available
            if not transcript_obj:
                try:
                    transcript_obj = next(iter(transcript_list))
                except StopIteration:
                    return None

            # Fetch and combine transcript segments
            fetched_transcript = transcript_obj.fetch()
            full_text = " ".join([snippet.text for snippet in fetched_transcript.snippets])
            return full_text

        except Exception as e:
            print(f"Failed to get transcript (video_id={video_id}): {e}")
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
_youtube_client_instance = None


def get_youtube_client() -> YouTubeMCPClient:
    """
    Get YouTubeMCPClient singleton instance

    Returns:
        YouTubeMCPClient instance
    """
    global _youtube_client_instance
    if _youtube_client_instance is None:
        _youtube_client_instance = YouTubeMCPClient()
    return _youtube_client_instance


if __name__ == "__main__":
    """Test code"""
    print("\n" + "="*60)
    print("YouTube MCP Client Test")
    print("="*60 + "\n")

    with YouTubeMCPClient() as client:
        # 1. List available tools
        print("1. Available tools:")
        tools = client.list_available_tools()
        for tool in tools:
            print(f"  - {tool.get('name')}: {tool.get('description', 'N/A')}")

        # 2. Get transcript test
        print("\n2. Get transcript test:")
        test_video_id = "kqtD5dpn9C8"  # Python for Beginners
        transcript = client.get_transcript(test_video_id, language="en")

        if transcript:
            print(f"Transcript retrieved successfully!")
            print(f"   Length: {len(transcript)} characters")
            print(f"   Preview: {transcript[:200]}...")
        else:
            print("Failed to get transcript")

    print("\nTest completed!")
